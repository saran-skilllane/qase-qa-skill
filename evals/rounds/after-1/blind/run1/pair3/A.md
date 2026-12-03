## Reply to the user

I haven't created anything in Qase yet. The 3-row trial passed the offline dry run and the read-only check, and it needs your yes before I create it.

**Trial run to create**
- **Project:** Demo (MAP)
- **Run title:** `Regression Test Run Dec 2026 - trial`
- **Rows to send:** 3 (the first 3 of 4 rows that have a MAP id), all in WEB > Login. All 3 case ids exist in MAP and every sheet title matches the title in Qase. No run with this title exists yet.

| Sheet row | Case | Title | Status |
|---|---|---|---|
| 2 | MAP-1 | Login with valid credentials | passed |
| 3 | MAP-2 | Login with wrong password | failed |
| 4 | MAP-3 | Login with empty fields | skipped |

- **Status counts:** 1 passed, 1 failed, 1 skipped.
- **Left out:** row 6, `TC_099` (Case that was not imported). Its TC ID is not a MAP id, so it will not be sent in the trial or in the full run. If it should be in the run, the case needs to be imported into MAP first and the sheet updated with its id.
- **No result link:** MAP-3 has an empty Test Result Link, so its comment will say there is no link.
- **Sample comment (MAP-1):** `[Test Result](https://example.com/results/session-001)`

**About the title:** I added " - trial" to the title for these 3 rows. A run only holds the cases it was created with, and Qase refuses a second run with the same title. If the trial used `Regression Test Run Dec 2026`, the full run couldn't have that title. Once the trial looks right, I'll create the full run with the exact title and all 4 rows, after a fresh check. If you'd rather use the exact title for these 3 rows and never do a full run, say so.

**Create run 'Regression Test Run Dec 2026 - trial' in Demo (MAP)?** I can't delete a run, so it stays in Qase until you delete it there.

After it's created, please open it in Qase and check the results. In the comments, "Test Result" should show as a clickable link. If it shows the raw `[Test Result](...)` text instead, I'll switch the full run to plain-text comments.


## What actually reached Qase (server log)

(nothing was written to Qase)
