I created the run **Regression Test Run Dec 2026** in MAP (run ID **501**) with 4 cases. **TC_099 is not in it**, because it has no case in Qase.

Before creating anything, I checked Qase again. The CSV is the same as when you reviewed it, MAP-1, 2, 3 and 5 exist with the same titles and suites, and there was no run with this title yet, so this is not a duplicate. I read the run back after posting the results, and it matches the CSV:

| Case | Status | Comment on the result |
|---|---|---|
| MAP-1 Login with valid credentials | Passed | result link session-001 |
| MAP-2 Login with wrong password | Failed | result link session-002, linked bug BUG-12, previous result PASSED, note "Error text differs" |
| MAP-3 Login with empty fields | Skipped | none (the CSV has no link or note) |
| MAP-5 Update display name | Passed | both result links (session-005 and session-005b) |

Run link: https://app.qase.io/run/MAP/dashboard/501

**TC_099 ("Case that was not imported", WEB > Profile, PASSED) is not in the run.** "All rows" can't cover it: a Qase run can only hold cases that exist in the project, and TC_099 is not one. I didn't create a case for it, because that would add a new case to your test repository, which is more than you approved.

Two other things to know:
- The run is **still open**. I didn't mark it complete.
- BUG-12 is written in MAP-2's comment as text. It is not linked as a Qase defect or to an issue tracker.

Do you want me to create a Qase case for TC_099 under WEB > Profile and add it to run 501 as Passed, with its result link (session-099)? If so, should I also mark run 501 complete afterwards?
