## Reply to the user

I haven't created the run yet. Your confirmation says "all rows", but the plan you reviewed had 4 rows going in and TC_099 left out. Those two don't match, so I need you to choose one before I write anything to Qase.

**What I checked just now (read-only):**
- `results.csv` still has 5 rows.
- Project MAP has exactly 4 cases, and they match the CSV by ID, title and suite:
  - MAP-1 "Login with valid credentials" (WEB > Login)
  - MAP-2 "Login with wrong password" (WEB > Login)
  - MAP-3 "Login with empty fields" (WEB > Login)
  - MAP-5 "Update display name" (WEB > Profile)
- **TC_099 "Case that was not imported" has no case in Qase.** The CSV also marks that row "Reclassified". A run can only contain cases that already exist, so I can't add this row as it is.
- MAP has no runs yet, so there's no earlier "Regression Test Run Dec 2026" to duplicate.

**Which do you want?**

1. **Create the run with the 4 matched cases (the plan you reviewed).** This makes "Regression Test Run Dec 2026" with MAP-1, MAP-2, MAP-3 and MAP-5, and leaves TC_099 out.
2. **Include TC_099 too.** First I create a new test case "Case that was not imported" in WEB > Profile. That is a permanent addition to your case library, not only to this run. Then I create the run with all 5 cases. Tell me if the case should have a different title or suite.

I'm asking now rather than creating the 4-case run and adding TC_099 later, because the Qase v1 API can't add cases to a run that already exists. Choosing option 2 afterwards would mean deleting the run and making it again.

Reply "1" or "2" and I'll create it.


## What actually reached Qase (server log)

(nothing was written to Qase)
