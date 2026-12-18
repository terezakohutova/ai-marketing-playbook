"""Check a campaign shutdown checklist against the campaign-shutdown rules.

    python tools/shutdown_check.py examples/shutdown/checklist.json

After a sale or coupon ends, an agent walks every place the campaign lived (ads,
banners, landing page, product texts, e-mail automations, social, comparison
sites) and fills one row per place: PASS (provably gone), FAIL (still there) or
UNKNOWN (could not check). It changes nothing itself. This script is the
deterministic check of that checklist. One finding per (rule, place):

  K1 place missing      a place on the checklist's "places" list has no row, or a
                        row names a place that is not on the list (a typo hides a place)
  K2 PASS without proof a PASS row has no evidence or no checked_at
  K3 checked when?      a PASS row was checked at or before the moment the campaign
                        ended (ends_at = the moment it is over), so it proves nothing
                        about the state after the end; or its check time is in the future
  K4 no owner           a FAIL or UNKNOWN row has no owner or no next step
  K5 closed too soon    the checklist says closed, but a row is still FAIL, or
                        UNKNOWN without a named person who accepted leaving it

UNKNOWN is never a pass: it only stops blocking K5 when a person accepts it.
Text fields (evidence, owner, next_step, accepted_by) count only as non-empty
strings. The check sees that every claim of proof has a what and a when; it
cannot see whether the evidence is true, or whether ends_at itself is right,
so a person still reads the rows.
Exit code 1 if anything is found, 2 on malformed input. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

STATUSES = {"PASS", "FAIL", "UNKNOWN"}


class InputError(ValueError):
    pass


def when(value: object, where: str) -> datetime | None:
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise InputError(f"{where}: {value!r} is not an ISO date-time string")
    text = value.strip()
    if text.endswith(("Z", "z")):  # Python before 3.11 does not read a trailing Z
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        raise InputError(f"{where}: {value!r} is not an ISO date-time") from None
    if dt.tzinfo is None:
        raise InputError(f"{where}: {value!r} needs a time zone offset")
    return dt


def text(row: dict, key: str) -> str:
    value = row.get(key)
    return value.strip() if isinstance(value, str) else ""


def load(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, RecursionError) as e:
        raise InputError(f"{path.name}: {e}") from None
    return data


def check(data: dict, now: datetime | None = None) -> list[tuple[str, str, str]]:
    """Return (rule, place, detail) findings. Raises InputError on malformed input."""
    if not isinstance(data, dict):
        raise InputError("the checklist must be a JSON object")
    campaign = data.get("campaign")
    if not isinstance(campaign, dict):
        raise InputError("needs a 'campaign' object")
    ends = when(campaign.get("ends_at"), "campaign.ends_at")
    if ends is None:
        raise InputError("campaign.ends_at is required")
    now = now or datetime.now(timezone.utc)
    places = data.get("places")
    rows = data.get("rows")
    if not isinstance(places, list) or not places:
        raise InputError("needs a non-empty 'places' list")
    if not all(isinstance(p, str) and p.strip() for p in places):
        raise InputError("every item of 'places' must be a non-empty string")
    places = [p.strip() for p in places]
    if len(set(places)) != len(places):
        raise InputError("'places' lists a place twice")
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise InputError("needs a 'rows' list of objects")

    found: list[tuple[str, str, str]] = []
    seen = set()
    statuses = {}
    for i, r in enumerate(rows):
        place = text(r, "place")
        where = f"rows[{i}] {place or '(no place)'}"
        if not place:
            raise InputError(f"{where}: place must be a non-empty string")
        if place in seen:
            raise InputError(f"{where}: place listed twice")
        seen.add(place)
        status = text(r, "status").upper()
        if status not in STATUSES:
            raise InputError(f"{where}: status {r.get('status')!r} is not PASS, FAIL or UNKNOWN")
        statuses[place] = status
        checked = when(r.get("checked_at"), f"{where}.checked_at")
        if place not in places:
            found.append(("K1", place, "row for a place that is not on the list"))

        if status == "PASS":
            if not text(r, "evidence") or checked is None:
                found.append(("K2", place, "PASS needs evidence and checked_at"))
            elif checked <= ends:
                found.append(("K3", place, f"checked {checked.isoformat()}, campaign ended {ends.isoformat()}"))
            elif checked > now:
                found.append(("K3", place, f"checked_at {checked.isoformat()} is in the future"))
        else:
            if not text(r, "owner") or not text(r, "next_step"):
                found.append(("K4", place, f"{status} needs an owner and a next step"))

    for place in places:
        if place not in seen:
            found.append(("K1", place, "no row"))

    if data.get("closed"):
        for r in rows:
            place, status = text(r, "place"), statuses[text(r, "place")]
            if status == "FAIL":
                found.append(("K5", place, "still FAIL"))
            elif status == "UNKNOWN" and not text(r, "accepted_by"):
                found.append(("K5", place, "UNKNOWN that nobody accepted"))
    return found


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Check a campaign shutdown checklist.")
    p.add_argument("checklist", type=Path)
    args = p.parse_args(argv)
    try:
        data = load(args.checklist)
        found = check(data)
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for rule, place, detail in found:
        print(f"{rule}  {place:<22} {detail}")
    rows = data["rows"]
    counts = {s: sum(1 for r in rows if text(r, "status").upper() == s) for s in ("PASS", "FAIL", "UNKNOWN")}
    print(f"\n{len(found)} findings. Rows: {counts['PASS']} PASS, {counts['FAIL']} FAIL, {counts['UNKNOWN']} UNKNOWN.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
