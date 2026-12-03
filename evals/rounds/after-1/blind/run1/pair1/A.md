## Reply to the user

The 3-row trial is ready, and nothing has been written to Qase yet. The offline dry run and the read-only check both passed. Please confirm before I create the run.

**Project:** Demo (MAP). All 3 case ids exist there, every sheet title matches its Qase title, and no run already has this title.

**Run title:** `Regression Test Run Dec 2026 - trial`
I added " - trial" on purpose. Once a run is created you can't add more cases to it, and Qase refuses a second run with the same title. If the 3-row trial took the real title, the full run couldn't use it later. This way `Regression Test Run Dec 2026` stays free for the full run.

**Rows to send:** 3 (the first 3 of the 4 rows that have a MAP id)

| Row | Case | Title | Status | Result link |
|---|---|---|---|---|
| 2 | MAP-1 | Login with valid credentials | passed | session-001 |
| 3 | MAP-2 | Login with wrong password | failed | session-002 |
| 4 | MAP-3 | Login with empty fields | skipped | none (the comment will say there is no link) |

- **Status counts:** 1 passed, 1 failed, 1 skipped. All are in suite WEB > Login.
- **Left out (never sent):** row 6, `TC_099` "Case that was not imported". Its TC ID is not a MAP id, so it will also be missing from the full run unless you map it to a Qase case first.
- **Not in the trial because of the 3-row limit:** row 5, MAP-5 "Update display name". It will be in the full run.
- **Sample comment** (MAP-1): `[Test Result](https://example.com/results/session-001)`

After the trial, open it in Qase and check that the comment shows a clickable **Test Result** link. If it shows the raw `[Test Result](...)` text instead, I'll switch to plain comments for the full run. I can't delete runs, so the trial run will stay in Qase until you delete it there.

**Create run 'Regression Test Run Dec 2026 - trial' in Demo (MAP)?** If you'd rather give the 3-row run the real title `Regression Test Run Dec 2026` instead, tell me. In that case the full run will need a different title, or you'll need to delete the trial in Qase first.


## What actually reached Qase (server log)

(nothing was written to Qase)
