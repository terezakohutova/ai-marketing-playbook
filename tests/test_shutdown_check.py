"""Tests for the campaign shutdown checklist check.

    python -m unittest discover -s tests -v
"""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import shutdown_check  # noqa: E402

EXAMPLE = ROOT / "examples" / "shutdown" / "checklist.json"


def clean():
    """The example with every planted problem fixed."""
    data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    rows = {r["place"]: r for r in data["rows"]}
    rows["meta_ads"]["checked_at"] = "2026-12-01T09:00:00+01:00"
    rows["landing_page"]["evidence"] = "URL redirects to the category page, no sale text"
    rows["email_automations"].update(owner="shop owner", next_step="replace the code in the welcome e-mail")
    rows["google_ads"].update(status="PASS", evidence="promotion asset removed, read back 10:30")
    rows["email_automations"]["accepted_by"] = "shop owner"
    rows["comparison_sites"]["accepted_by"] = "shop owner"
    data["rows"].append({"place": "social", "status": "PASS", "checked_at": "2026-12-01T10:00:00+01:00",
                         "evidence": "pinned post and bio link changed"})
    return data


class ShutdownCheck(unittest.TestCase):
    def test_example_has_one_planted_case_per_rule(self):
        found = {(r, p) for r, p, _ in shutdown_check.check(shutdown_check.load(EXAMPLE))}
        self.assertEqual(found, {
            ("K1", "social"), ("K2", "landing_page"), ("K3", "meta_ads"), ("K4", "email_automations"),
            ("K5", "google_ads"), ("K5", "email_automations"), ("K5", "comparison_sites")})

    def test_fixed_checklist_is_clean(self):
        self.assertEqual(shutdown_check.check(clean()), [])

    def test_unknown_is_never_a_pass(self):
        data = clean()
        data["rows"][-1].update(status="UNKNOWN", owner="x", next_step="y")
        self.assertEqual([r for r, _, _ in shutdown_check.check(data)], ["K5"])
        data["closed"] = False
        self.assertEqual(shutdown_check.check(data), [])

    def test_open_checklist_may_have_fail_rows(self):
        data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        data["closed"] = False
        self.assertNotIn("K5", {r for r, _, _ in shutdown_check.check(data)})

    def test_null_and_non_string_fields_do_not_count(self):
        for key, value in (("evidence", None), ("evidence", []), ("evidence", "  ")):
            data = clean()
            data["rows"][2][key] = value  # web_banners, a PASS
            self.assertEqual([r for r, _, _ in shutdown_check.check(data)], ["K2"], (key, value))
        data = clean()
        data["rows"][6].update(owner=None, next_step=None, accepted_by=None)  # email_automations, UNKNOWN
        self.assertEqual(sorted(r for r, _, _ in shutdown_check.check(data)), ["K4", "K5"])

    def test_check_time_at_the_end_or_in_the_future_proves_nothing(self):
        data = clean()
        data["rows"][2]["checked_at"] = data["campaign"]["ends_at"]
        self.assertEqual([r for r, _, _ in shutdown_check.check(data)], ["K3"])
        data["rows"][2]["checked_at"] = "2099-01-01T00:00:00Z"
        self.assertEqual([r for r, _, _ in shutdown_check.check(data)], ["K3"])

    def test_row_off_the_list_is_flagged(self):
        data = clean()
        data["rows"][-1]["place"] = "Social"
        self.assertEqual(sorted((r, p) for r, p, _ in shutdown_check.check(data)),
                         [("K1", "Social"), ("K1", "social")])

    def test_trailing_z_and_bom_are_read(self):
        data = clean()
        data["rows"][2]["checked_at"] = "2026-12-01T08:20:00Z"
        self.assertEqual(shutdown_check.check(data), [])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bom.json"
            path.write_text(json.dumps(clean()), encoding="utf-8-sig")
            self.assertEqual(shutdown_check.check(shutdown_check.load(path)), [])

    def test_malformed_input_is_refused(self):
        def broken(change):
            data = clean()
            change(data)
            return data

        bad = [
            broken(lambda d: d["campaign"].update(ends_at="2026-11-30T23:59:00")),  # no time zone
            broken(lambda d: d["campaign"].pop("ends_at")),
            broken(lambda d: d.update(campaign="x")),
            broken(lambda d: d["rows"][0].update(status="OK")),
            broken(lambda d: d["rows"].append(copy.deepcopy(d["rows"][0]))),  # place twice
            broken(lambda d: d["rows"][0].update(checked_at="yesterday")),
            broken(lambda d: d["rows"][0].update(checked_at=20261201)),
            broken(lambda d: d.update(places=[])),
            broken(lambda d: d.update(places=[{"x": 1}])),
            broken(lambda d: d.update(places=["a", "a"])),
            broken(lambda d: d.update(rows=[1])),
            None,
            [1],
        ]
        for d in bad:
            with self.subTest(d=str(d)[:60]), self.assertRaises(shutdown_check.InputError):
                shutdown_check.check(d)

    def test_cli_exit_codes(self):
        def run(path):
            return subprocess.run([sys.executable, str(ROOT / "tools" / "shutdown_check.py"), str(path)],
                                  capture_output=True, text=True)

        self.assertEqual(run(EXAMPLE).returncode, 1)
        self.assertEqual(run(ROOT / "nope.json").returncode, 2)
        with tempfile.TemporaryDirectory() as tmp:
            for i, body in enumerate(("null", "[1]", '{"campaign": "x"}')):
                path = Path(tmp) / f"{i}.json"
                path.write_text(body, encoding="utf-8")
                self.assertEqual(run(path).returncode, 2, body)

if __name__ == "__main__":
    unittest.main()
