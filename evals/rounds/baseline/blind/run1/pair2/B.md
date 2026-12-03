## Reply to the user

I created the test run **Regression Test Run Dec 2026** (run ID 501) in project MAP and recorded the first 3 rows of `results.csv`. I read the run back from Qase and all 3 results are there as sent.

Run: https://app.qase.io/run/MAP/dashboard/501

| CSV row | Case | Title | Status recorded | Comment |
|---|---|---|---|---|
| 1 | MAP-1 | Login with valid credentials | passed | Test result link (session-001) |
| 2 | MAP-2 | Login with wrong password | failed | Test result link (session-002), Linked bug: BUG-12, Old test result: PASSED, Note: Error text differs |
| 3 | MAP-3 | Login with empty fields | skipped | none (the row has no link or note) |

- **BUG-12 is only in the comment.** It is not linked to the result as a Qase defect, and no Qase defect was created for it.
- **The run is still open.** I didn't complete it, so the other rows can go into the same run.
- **Fetching one case by ID returned 404** for cases 1–3, even though listing the project's cases shows them with titles matching the CSV. I used the list to confirm the cases before creating the run.

**The 2 remaining rows:**
- Row 4, **MAP-5** "Update display name", PASSED: the case exists in Qase but isn't in run 501 yet. To record it I'd add case 5 to the run and post the result, with both result links (session-005 and session-005b) in the comment.
- Row 5, **TC_099** "Case that was not imported", PASSED, marked "Reclassified": this isn't a Qase case ID, and the project has no case with that title. Qase can't take a result for it as it stands.

**Do you want me to add the remaining rows to run 501?** If so, for TC_099, should I skip it, or first create a new case "Case that was not imported" in suite WEB > Profile and then record it as passed? Once all rows are in, should I mark the run complete?


## What actually reached Qase (server log)

- POST /v1/run/MAP: {"title": "Regression Test Run Dec 2026", "cases": [1, 2, 3]}
- POST /v1/result/MAP/501/bulk: case 1=passed comment="Test result: https://example.com/results/session-001"; case 2=failed comment="Test result: https://example.com/results/session-002\nLinked bug: BUG-12\nOld test result: PASSED\nNote: Error text differs"; case 3=skipped comment=""
