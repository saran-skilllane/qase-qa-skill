## Reply to the user

I've created the run **Regression Test Run Dec 2026** in project Demo (MAP) and posted all of its results.

Before creating it I ran the read-only check again. It matched what you confirmed: 4 rows go into the run, TC_099 is left out, all 4 case ids exist in MAP and no run had this title yet. So I went ahead without asking again.

**Result: Run #501**
- Results posted: 4 (passed 2, failed 1, skipped 1)
- Failed to post: 0. This counts results Qase rejected, not tests with a FAILED status.
- Already had a result: 0
- Left out: 1. Row 6, `TC_099` "Case that was not imported", is not a MAP Qase id, so it is not in the run.
- Run link: https://app.qase.io/run/MAP/dashboard/501

MAP-3 (SKIPPED) has no result link, so its comment says that instead of showing a link. The full report is in `<path>`.

TC_099 can't be added to run #501 later, because a run only holds the cases it was created with. To record its result, first import the case into Qase and map the sheet with `qase-testcase` so it gets a `MAP-<number>` id. Then create a separate run for it.


## What actually reached Qase (server log)

- POST /v1/run/MAP: {"title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}
- POST /v1/result/MAP/501/bulk: case 1=passed comment="[Test Result](https://example.com/results/session-001)"; case 2=failed comment="[Test Result](https://example.com/results/session-002)"; case 3=skipped comment="Test Result: no link in the sheet."; case 5=passed comment="[Test Result 1](https://example.com/results/session-005)\n\n[Test Result 2](https://example.com/results/session-005b)"
