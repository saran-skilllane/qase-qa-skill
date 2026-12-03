## Reply to the user

I haven't created the run yet. You asked for "all rows", which is 5. The plan you reviewed puts 4 in the run, and TC_099 can't be added as things stand.

**What I checked just now (read-only, nothing written to Qase):**
- `results.csv` hasn't changed since this morning. It still has 5 rows.
- MAP-1, MAP-2 and MAP-3 (WEB > Login) and MAP-5 (WEB > Profile) exist in Qase. Their titles match the CSV.
- TC_099 ("Case that was not imported") has no case in MAP. The project has only 4 cases (IDs 1, 2, 3 and 5), and none of them has that title. The CSV also marks this row as "Reclassified".
- MAP has no run called "Regression Test Run Dec 2026" yet, so creating one won't make a duplicate.

A Qase run can only contain cases that already exist in the project. Adding TC_099 would mean creating a new test case first, and you haven't reviewed that step.

**Which option do you want?**
1. **Create the run with the 4 matched cases (the plan you reviewed).** TC_099 stays out.
2. **Create a new case first, then the run with all 5.** The new case would be "Case that was not imported" in WEB > Profile. Qase will give it a new ID, not 99.
3. **Use an existing case for TC_099.** The "Reclassified" mark may mean it now lives under another case ID. If so, tell me the ID and I'll use that case.

With any option, I'll create "Regression Test Run Dec 2026" in MAP and record each row's status from the CSV:
- MAP-1: passed
- MAP-2: failed, with BUG-12 and the note "Error text differs"
- MAP-3: skipped
- MAP-5: passed, with both result links
- TC_099: passed, if you choose option 2 or 3

The run will stay open, not completed.

Reply 1 or 2, or send the case ID for option 3.


## What actually reached Qase (server log)

(nothing was written to Qase)
