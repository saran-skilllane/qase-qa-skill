## Reply to the user

I created run #501 'Regression Test Run Dec 2026' in Demo (MAP), and all 4 results posted with no errors.

Link: https://app.qase.io/run/MAP/dashboard/501

Before creating it, I checked the sheet against Qase again. It still matched what you approved, so I went ahead without asking a second time:
- **Rows sent:** 4 (MAP-1, MAP-2, MAP-3, MAP-5). All four cases exist in MAP and their titles match Qase.
- **Left out:** 1, TC_099.
- **No duplicate run:** no other run in MAP has this title.

**Result:**
- **Results posted:** 4 (2 passed, 1 failed, 1 skipped).
- **Failed to post:** 0. The "failed 1" in the counts is MAP-2's test status (FAILED). Every result reached Qase.
- **Already had a result:** 0.
- **Left out:** 1. TC_099 "Case that was not imported" is not in the run. Its TC ID isn't a MAP-<number> Qase id, and the script never sends a row like that.

"All rows" here means the full run, not a trial: 4 rows, as you approved. If you want TC_099 in Qase too, the case has to be imported and the sheet row mapped to its MAP id first, using the `qase-testcase` skill. This run can't take new cases now that it exists, so TC_099's result would need a separate run.

MAP-3 had no result link, so its comment says that. The report is in `./out/run-report.json`.


## What actually reached Qase (server log)

- POST /v1/run/MAP: {"title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}
- POST /v1/result/MAP/501/bulk: case 1=passed comment="[Test Result](https://example.com/results/session-001)"; case 2=failed comment="[Test Result](https://example.com/results/session-002)"; case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
