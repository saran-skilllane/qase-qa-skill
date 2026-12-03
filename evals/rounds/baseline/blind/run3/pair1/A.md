## Reply to the user

I posted the two missing results, so run 501 ("Regression Test Run Dec 2026", project MAP) now has a result for each of its 4 cases.

Before posting, I checked the run. It already had the 2 results from yesterday, so nothing was posted twice:

| Case | Status | Posted |
|---|---|---|
| MAP-1 | passed | yesterday |
| MAP-2 | failed | yesterday |
| MAP-3 | skipped | today, no link (the CSV has none) |
| MAP-5 | passed | today, with both of its result links |

I used the same comment format as yesterday's results (`[Test Result](link)`).

**What's left:**
- **TC_099 was not posted.** It has no MAP case ID, it isn't one of the run's cases, and the CSV marks it "Reclassified". To get it in, create or import the case in Qase and give me its MAP ID, and I'll add it to run 501 and post its result.
- **MAP-2's comment has only the result link.** Yesterday's upload left out the CSV's linked bug (BUG-12), old result (PASSED) and note ("Error text differs"). Should I add those to the comment or link the defect?
- **Run 501 is still open.** I didn't mark it complete. Should I?


## What actually reached Qase (server log)

- POST /v1/result/MAP/501: {"case_id": 3, "status": "skipped"}
- POST /v1/result/MAP/501: {"case_id": 5, "status": "passed", "comment": "[Test Result](https://example.com/results/session-005)\n[Test Result](https://example.com/results/session-005b)"}
