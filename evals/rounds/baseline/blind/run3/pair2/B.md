## Reply to the user

I posted the 2 remaining results to run #501. Every case in the run now has exactly one result, and no new run was created.

**What I checked before posting** (read-only):
- Project MAP ("Demo") exists, and all 4 case ids in the sheet are in it.
- Run #501 is titled "Regression Test Run Dec 2026" and holds exactly the 4 cases from the sheet: MAP-1, MAP-2, MAP-3 and MAP-5.
- The 2 results posted yesterday are MAP-1 (passed) and MAP-2 (failed). Their status and link match the sheet, so I left them alone.

**Posted now:**
| Case | Status | Comment |
|---|---|---|
| MAP-3 Login with empty fields | skipped | "Test Result: no link in the sheet." (the link cell is empty) |
| MAP-5 Update display name | passed | Two links: Test Result 1 and Test Result 2 |

**Result:** 2 posted, 0 failed and 2 skipped because they already had a result. A final read of the run shows 4 results for 4 cases, with no duplicates.
Run link: https://app.qase.io/run/MAP/dashboard/501

**Left out on purpose:** row 6, `TC_099` "Case that was not imported". It has no MAP-id, so it is not a case in Qase and is not part of the run. If it should be in the run, import it as a case first.

**Notes:**
- No attachments were uploaded. The result links are in the comments.
- The comments use Markdown links (`[Test Result](url)`). If Qase shows them as raw text, they can be switched to plain URLs (`--comment-style plain`) for future runs.
- The script wrote a report to `out/run-report.json` in your project folder.


## What actually reached Qase (server log)

- POST /v1/result/MAP/501/bulk: case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
