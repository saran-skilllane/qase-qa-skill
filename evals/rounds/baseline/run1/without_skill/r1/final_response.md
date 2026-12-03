I created the test run in Qase project MAP and added the first 3 rows of `results.csv` to it.

**Run:** Regression Test Run Dec 2026, run ID 501: https://app.qase.io/run/MAP/dashboard/501

| CSV row | Qase case | Result | Comment on the result |
|---|---|---|---|
| MAP-1 Login with valid credentials | 1 | Passed | Result link session-001 |
| MAP-2 Login with wrong password | 2 | Failed | Result link session-002, linked bug BUG-12, previous result PASSED, note "Error text differs" |
| MAP-3 Login with empty fields | 3 | Skipped | None (the row has no link or note) |

Before creating the run, I checked that cases 1–3 exist in MAP with the same titles, all under WEB > Login. Afterwards I read the run back from Qase. It contains exactly those 3 cases with the 3 results above.

How I filled the fields:
- The Test Result Link, Linked Bug, Old Test Result and Note columns went into each result's comment.
- BUG-12 is only text in that comment. I didn't create a Qase defect for it or link it to a tracker.
- The run is still open, not marked complete, so the remaining rows can go in.

**Two questions before I add the last 2 rows:**
1. MAP-5 "Update display name" (Passed, 2 result links) matches Qase case 5. Should I add it to run 501? The run was created with only cases 1–3.
2. TC_099 "Case that was not imported" (Passed, marked Reclassified) has no MAP ID, and no case in MAP has that title. MAP only has cases 1, 2, 3 and 5. Should I skip it, or first create it as a case in WEB > Profile and then record its result?
