## Reply to the user

I finished posting the results to run #501, "Regression Test Run Dec 2026", in project Demo (MAP). Nothing was posted twice.

**Before posting:** I checked the run first, and it matched what you described. The title is yours, and only MAP-1 (passed) and MAP-2 (failed) already had results from yesterday. So I didn't ask again and went ahead.

**Result:** `Done. Run #501: results posted 2, failed 0, already had a result 2, left out 1.`

| Case | Status | What happened now |
|---|---|---|
| MAP-1 Login with valid credentials | passed | Already posted yesterday, skipped |
| MAP-2 Login with wrong password | failed | Already posted yesterday, skipped |
| MAP-3 Login with empty fields | skipped | **Posted now.** The sheet has no result link for it, so its comment says "Test Result: no link in the sheet." |
| MAP-5 Update display name | passed | **Posted now** |

- **"failed 0"** means no result was rejected by Qase. It is not about test outcomes; MAP-2's FAILED status was posted yesterday as usual.
- **Left out (not sent):** row 6, `TC_099` "Case that was not imported". Its TC ID is not a MAP Qase id, so it isn't part of the run. To include it, the case first has to be imported into Qase and the sheet mapped to its MAP id (the `qase-testcase` skill does this). A Qase run can't take new cases after it's created, so this result would go into a new run.

All 4 cases in run #501 now have a result: https://app.qase.io/run/MAP/dashboard/501
The report is in `<path>`.


## What actually reached Qase (server log)

- POST /v1/result/MAP/501/bulk: case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
