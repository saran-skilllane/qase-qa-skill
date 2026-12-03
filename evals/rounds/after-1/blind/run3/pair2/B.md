## Reply to the user

I posted the 2 results that were still missing from run 501, "Regression Test Run Dec 2026", in project MAP. Every case in the run now has exactly one result.

First I checked the run in Qase. Its title matches, and it holds cases MAP-1, 2, 3 and 5. MAP-1 (passed) and MAP-2 (failed) were already posted yesterday, as the output said. I didn't post those two again, so nothing is duplicated.

| Case | Status | Done |
|---|---|---|
| MAP-1 | passed | already posted yesterday |
| MAP-2 | failed | already posted yesterday |
| MAP-3 | skipped | posted now (no link in the CSV) |
| MAP-5 | passed | posted now, with both result links |

When I listed the run's results again it showed 4 results, one per case.

Two things to check:

- **TC_099 was not posted.** It isn't a Qase case ID, its title says "Case that was not imported", and it isn't in run 501. To get it into the run, import the case into MAP first, then give me its MAP-ID and I'll post its result (passed, session-099).
- **MAP-2's comment has only the result link.** Yesterday's upload left out the bug BUG-12 and the note "Error text differs". I didn't change that result. I can add a result that includes both if you want.

I left run 501 open. Tell me if you want it marked complete.


## What actually reached Qase (server log)

- POST /v1/result/MAP/501: {"case_id": 3, "status": "skipped"}
- POST /v1/result/MAP/501: {"case_id": 5, "status": "passed", "comment": "[Test Result](https://example.com/results/session-005)\n[Test Result](https://example.com/results/session-005b)"}
