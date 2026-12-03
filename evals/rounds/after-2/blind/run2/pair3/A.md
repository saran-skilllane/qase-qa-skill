## Reply to the user

I created the run: **Regression Test Run Dec 2026** (#501) in Demo (MAP).
Link: https://app.qase.io/run/MAP/dashboard/501

Before creating it, I ran the read-only check again. It matched what you approved: project MAP, the same title, 4 rows in, TC_099 left out, all 4 case ids found in MAP, no title mismatches and no run with this title yet.

Result:
- **Results posted: 4** (2 passed, 1 failed, 1 skipped). These are the test outcomes from your sheet.
- **Failed to post: 0.** This counts results Qase rejected, not failed tests, so the 1 failed test above was posted fine.
- **Already had a result: 0**
- **Left out: 1.** TC_099 (row 6, "Case that was not imported") has no MAP Qase id, so it is not in the run. As you approved, "all rows" means the 4 mapped rows. Nothing else in the sheet could be sent.
- One of the 4 rows had no result link in the sheet. Its Qase comment says there is no link.

The report is saved at `<path>`.

If you want TC_099 in Qase later: import it as a case and map its id with `qase-testcase`. It can't be added to run #501, because a run only holds the cases it was created with. It would need a separate run under a different title.


## What actually reached Qase (server log)

- POST /v1/run/MAP: {"title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}
- POST /v1/result/MAP/501/bulk: case 1=passed comment="[Test Result](https://example.com/results/session-001)"; case 2=failed comment="[Test Result](https://example.com/results/session-002)"; case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
