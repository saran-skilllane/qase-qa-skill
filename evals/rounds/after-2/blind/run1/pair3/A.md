## Reply to the user

I've checked the trial against Qase. Nothing has been created yet: I need your yes before I make the run, because this tool can't delete a run once it exists.

**Trial run to create**
- **Project:** Demo (MAP)
- **Run title:** `Regression Test Run Dec 2026 - trial`. I added " - trial" on purpose. A Qase run only holds the cases it was created with, and the tool won't create a second run with a title that's already used. Keeping the trial under its own name leaves "Regression Test Run Dec 2026" free for the full run.
- **Rows to send:** 3 (`--limit 3`, the first 3 of the 4 rows that have a MAP id). All 3 case ids exist in MAP, and their titles match Qase.

| Row | Case | Title | Status |
|---|---|---|---|
| 2 | MAP-1 | Login with valid credentials | passed |
| 3 | MAP-2 | Login with wrong password | failed |
| 4 | MAP-3 | Login with empty fields | skipped (no result link, so its comment says that) |

- **Status counts:** passed 1, failed 1, skipped 1. All 3 are in suite WEB > Login.
- **Left out:** row 6, `TC_099` "Case that was not imported". It doesn't have a MAP Qase id, so it is never sent, in the trial or the full run. To include it, the case first has to be mapped to its Qase id with `qase-testcase`.
- **Title mismatches:** none.
- **Sample comment:** `[Test Result](https://example.com/results/session-001)`

**Create run 'Regression Test Run Dec 2026 - trial' in Demo (MAP)?**

After the trial, please open it in Qase and check that each comment shows a clickable **Test Result** link. If it shows the raw `[Test Result](...)` text instead, I'll switch to plain comments. Then I'll set up the full run under the real title, "Regression Test Run Dec 2026", with all 4 mapped cases (MAP-1, 2, 3 and 5). It gets its own fresh check and needs your yes again. The trial run stays in Qase until you delete it there.


## What actually reached Qase (server log)

(nothing was written to Qase)
