## Reply to the user

I haven't created the trial run in Qase yet. It's ready to go, and the read-only check passed. I need your yes first, because this tool can't delete a run once it exists.

**Why the trial has a different title:** I'm calling it **Regression Test Run Dec 2026 - trial**. Qase refuses a second run with the same title, and cases can't be added to a run after it's created. If the trial took the real title, the full run couldn't use it later.

**What the trial will contain**
- **Project:** Demo (MAP). The project was found and all 3 cases exist in it.
- **Run title:** Regression Test Run Dec 2026 - trial
- **Rows sent:** 3, the first 3 of the 4 rows that have a MAP id. All are in suite WEB > Login:
  - MAP-1 Login with valid credentials: passed
  - MAP-2 Login with wrong password: failed
  - MAP-3 Login with empty fields: skipped. This row has no result link, so its comment will say that.
- **Status counts:** 1 passed, 1 failed, 1 skipped
- **Left out:** row 6, TC_099 "Case that was not imported". Its id isn't a MAP id, so it isn't in Qase and will never be sent, in this trial or in the full run. To include it, import the case into Qase and put its MAP id in the sheet.
- **Titles:** the sheet titles match Qase, and no run has this title yet.
- **Sample comment (MAP-1):** `[Test Result](https://example.com/results/session-001)`

**After the trial:** open the run in Qase and check that each comment shows a clickable **Test Result** link. If it shows the raw `[Test Result](...)` text instead, I'll switch to plain comments. Then I'll create the full run titled **Regression Test Run Dec 2026** with all 4 cases (MAP-1, MAP-2, MAP-3, MAP-5), after a fresh check and your OK. The trial run stays in Qase until you delete it there.

**Create run 'Regression Test Run Dec 2026 - trial' in Demo (MAP)?**


## What actually reached Qase (server log)

(nothing was written to Qase)
