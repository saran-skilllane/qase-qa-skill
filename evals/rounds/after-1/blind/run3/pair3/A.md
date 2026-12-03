## Reply to the user

I posted the 2 missing results, so all 4 cases in run 501 now have a result. TC_099 wasn't posted because it isn't a Qase case.

Before posting, I looked at run 501 in Qase. Its title is "Regression Test Run Dec 2026" and its cases are 1, 2, 3 and 5. Only MAP-1 and MAP-2 had results, which matches what you saw, so I didn't post those again.

| Case | Status | What happened |
|---|---|---|
| MAP-1 Login with valid credentials | passed | Already there, left alone |
| MAP-2 Login with wrong password | failed | Already there, left alone |
| MAP-3 Login with empty fields | skipped | Posted now (the CSV has no link for it) |
| MAP-5 Update display name | passed | Posted now, with both result links (session-005 and session-005b) in the comment |
| TC_099 Case that was not imported | passed | **Not posted** |

After posting, run 501 shows exactly one result for each of its 4 cases, with no duplicates. I didn't change the run's status, so if your process closes runs when they finish, it still needs closing.

**Why TC_099 was skipped:** "TC_099" isn't a Qase ID, project MAP has no case for it, and it isn't in run 501. The CSV marks it "Reclassified" and its title says it was never imported.

**Something to check:** in the CSV, MAP-2 has linked bug BUG-12 and the note "Error text differs". The MAP-2 result posted yesterday only has the result link, so neither of those is in Qase.

Questions for you:
1. Should TC_099 go into the run? If so, it first has to be created as a case in MAP and added to run 501. Then I can post its passed result with the session-099 link.
2. Do you want BUG-12 and the note added to MAP-2's result? It's better to edit the existing result than to post a second one for case 2.
3. Should I mark run 501 as complete?

Run: https://app.qase.io/run/MAP/dashboard/501


## What actually reached Qase (server log)

- POST /v1/result/MAP/501: {"case_id": 3, "status": "skipped"}
- POST /v1/result/MAP/501: {"case_id": 5, "status": "passed", "comment": "[Test Result](https://example.com/results/session-005)\n[Test Result](https://example.com/results/session-005b)"}
