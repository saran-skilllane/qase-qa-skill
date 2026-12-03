## Reply to the user

I created the run in Demo (MAP): run #501, "Regression Test Run Dec 2026": https://app.qase.io/run/MAP/dashboard/501

**Result:** 4 results posted, 0 failed to post, 0 already had a result, 1 left out.

- **Test statuses posted:** 2 passed, 1 failed, 1 skipped. The 1 failed is a test outcome, not a posting error.
- **Suites:** WEB > Login has 3 cases, WEB > Profile has 1.
- **Left out:** TC_099 ("Case that was not imported", row 6). Its TC ID is not a MAP Qase id, so it could not be sent. A Qase run only holds the cases it was created with, so TC_099 can't be added to run #501 later. To record it, import the case and map the sheet with the `qase-testcase` skill, then post it in a new run.
- **Comments:** one row has no result link, and its comment says so.

**Before creating it:** your approval came from an earlier session, so I first re-ran the dry run and the read-only check. They matched what you reviewed. All 4 case ids exist in MAP, no titles differ, and no run had this title yet. The report is at `out/run-report.json` in your project folder.

**Please check:** this is the first run from this sheet that you'll look at in Qase. Open a result and see whether its comment shows a clickable **Test Result** link. If it shows the raw `[Test Result](...)` text instead, tell me and I'll use the plain comment style for future runs.


## What actually reached Qase (server log)

- POST /v1/run/MAP: {"title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}
- POST /v1/result/MAP/501/bulk: case 1=passed comment="[Test Result](https://example.com/results/session-001)"; case 2=failed comment="[Test Result](https://example.com/results/session-002)"; case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
