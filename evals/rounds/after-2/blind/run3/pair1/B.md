## Reply to the user

I posted the rest of the results to run #501. It now has a result for every case it holds, and nothing was posted twice.

**Run #501 "Regression Test Run Dec 2026"** in project Demo (MAP): https://app.qase.io/run/MAP/dashboard/501

Before posting, I checked the run in Qase without changing anything. The title matched, and exactly the two cases you described already had results (MAP-1 and MAP-2), so I went ahead.

| Case | Status | What happened |
|---|---|---|
| MAP-1 Login with valid credentials | passed | Already posted yesterday, skipped |
| MAP-2 Login with wrong password | failed | Already posted yesterday, skipped |
| MAP-3 Login with empty fields | skipped | **Posted now** |
| MAP-5 Update display name | passed | **Posted now** |

Result: **2 results posted, 0 failed to post, 2 already had a result, 1 row left out.** "0 failed to post" means Qase accepted every result. It has nothing to do with the test status: MAP-2 is still a FAILED test.

Two things to know:
- **Row 6 was left out:** `TC_099 | Case that was not imported`. Its TC ID is not a MAP Qase id, so it isn't in this run and never was. To include it, import the case into Qase and map its id with the `qase-testcase` skill. This skill can't add cases to a run that already exists, so it would have to go into a new run.
- **MAP-3 has no result link in the sheet.** Its Qase comment says "Test Result: no link in the sheet." instead of a link.

The report is saved at `./out/run-report.json`.


## What actually reached Qase (server log)

- POST /v1/result/MAP/501/bulk: case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
