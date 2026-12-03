## Reply to the user

I haven't created anything in Qase yet. The read-only check passed, and the run needs your OK first because I can't delete it once it exists.

**What the trial would send to project Demo (MAP)**

Run title: **Regression Test Run Dec 2026**. It would hold the first 3 rows of `./results.csv`, all in suite WEB > Login:

| Case | Title | Status | Comment |
|---|---|---|---|
| MAP-1 | Login with valid credentials | passed | `[Test Result](https://example.com/results/session-001)` |
| MAP-2 | Login with wrong password | failed | `[Test Result](https://example.com/results/session-002)` |
| MAP-3 | Login with empty fields | skipped | `Test Result: no link in the sheet.` (the link cell is empty) |

**What the check confirmed**
- The project exists and is called **Demo**.
- All 3 case ids exist in MAP, and their titles match the sheet.
- There's no run with this title yet.

**Not in this trial**
- Row 5, MAP-5 "Update display name", is outside the first 3 rows.
- Row 6, `TC_099` "Case that was not imported", is never sent because it has no Qase id.
- The Linked Bug, Old Test Result, Note and Reclassified columns are ignored.

**Before you confirm**
- **The title gets used up by the trial.** Running it again with the same title is refused, so you can't later do a full run under that name. Adding MAP-5 afterwards would mean continuing this run with `--run-id`. That posts only the cases that don't have a result yet, but it doesn't add cases to the run, and nobody has checked yet whether Qase accepts a result for a case outside the run. If you want the full run under this title later, use a trial title such as "Regression Test Run Dec 2026 - trial" now.
- This path hasn't been tested against a live Qase workspace. After the trial, open the run and check that the comment shows **Test Result** as a clickable link. If it shows the raw Markdown instead, I'll switch to `--comment-style plain`.
- Files are not uploaded as attachments. Only the links go in the comments.

**Shall I create the run in Demo (MAP) titled "Regression Test Run Dec 2026" (or the trial title) with these 3 results?** On your yes I'll run it with `--apply` and send you the run link and how many results were posted.


## What actually reached Qase (server log)

(nothing was written to Qase)
