# Campaign shutdown checklist

[`checklist.json`](checklist.json) is an invented checklist in the shape the [campaign shutdown](../../campaign-shutdown.md) pattern uses: one row per place the sale lived, each PASS, FAIL or UNKNOWN, with evidence, the time it was checked, and for anything not PASS an owner and a next step. [`tools/shutdown_check.py`](../../tools/shutdown_check.py) checks it.

Planted problems, one per rule: social media has no row at all (K1); the landing page is marked PASS with no evidence (K2); the ads were "checked" six hours before the sale ended (K3); an e-mail automation is UNKNOWN with nobody named to check it (K4); and the checklist is marked closed while one row is still FAIL and two UNKNOWN rows were never accepted by a person (K5).

```bash
python tools/shutdown_check.py examples/shutdown/checklist.json
```

```
K3  meta_ads               checked 2026-11-30T18:00:00+01:00, campaign ended 2026-12-01T00:00:00+01:00
K2  landing_page           PASS needs evidence and checked_at
K4  email_automations      UNKNOWN needs an owner and a next step
K1  social                 no row
K5  google_ads             still FAIL
K5  email_automations      UNKNOWN that nobody accepted
K5  comparison_sites       UNKNOWN that nobody accepted

7 findings. Rows: 6 PASS, 1 FAIL, 2 UNKNOWN.
```

The check does not look at any ad account or website. It checks that every claim of proof has a what and a when, after the end, which is the part people skip when a sale ends at midnight. Whether the evidence is true is still for a person to read.
