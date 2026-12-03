## Reply to the user

I checked run #501 against your sheet but haven't posted anything yet. The skill needs your yes before it writes to Qase, so the last 2 results are waiting on you.

**What the read-only check found**
- Project: Demo (MAP). Run #501 is titled "Regression Test Run Dec 2026", so it's the right run.
- All 4 MAP case ids in the sheet exist in Qase, and every sheet title matches its Qase title.
- MAP-1 and MAP-2 already have results in run #501. They'll be skipped, so nothing gets posted twice.
- 2 results are left to post:
  - **MAP-3** Login with empty fields: SKIPPED. The sheet has no result link for it, so its comment will say "Test Result: no link in the sheet."
  - **MAP-5** Update display name: PASSED. It has two links, posted as "Test Result 1" and "Test Result 2".
- Left out: **row 6, TC_099** "Case that was not imported". It has no MAP id, so it was never part of the run and won't be posted. To include it, the case has to be imported into Qase and the sheet mapped first.

**Before you answer**
- Open MAP-1 or MAP-2 in run #501. If its comment shows raw `[Test Result](...)` text instead of a clickable link, tell me and I'll post the last 2 as plain-text comments so they match.
- The check can't see which cases run #501 contains. If MAP-3 or MAP-5 isn't in the run, Qase will refuse that result. The script will list it as "failed to post" with Qase's reason. The other result still goes through.

**Post the remaining 2 results (MAP-3, MAP-5) into run #501 "Regression Test Run Dec 2026" in MAP?** If you say yes, I'll run:

```
python3 <skill>/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026" --run-id 501 --apply
```

After that I'll report posted / failed to post / already had a result / left out, with the run link: https://app.qase.io/run/MAP/dashboard/501


## What actually reached Qase (server log)

(nothing was written to Qase)
