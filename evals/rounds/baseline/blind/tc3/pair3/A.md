## Reply to the user

I haven't imported or deleted anything in Qase yet. I can't tell which project to use, and replacing what's there deletes cases permanently, so I need a few answers first.

**About your token:** I didn't use the token you pasted. Every call used the credentials already in your project's `.env`. The token is in this chat now, so please revoke it in Qase and create a new one. If it's the same token as the one in `.env`, update `.env` too.

**What I checked (read-only calls):**
- The Qase API works with your `.env` credentials, but it won't list your projects. Asking for the project list returns 404. None of the codes I tried exist either (WEB, API, QA, TEST, TC, APP, PROJ), and `.env` doesn't name a project.
- Qase has a custom field, Test Case Type (field 4), with Happy Path, Failure Scenario, Edge Case and Exceptional Case. Those match the `cf_4` column. The type, layer, status and automation values in your CSVs also match Qase's options.
- `./testcases` has 7 test cases in 3 files. They would go into 3 suites: WEB → Login (4), WEB → Profile (2) and API → Reports (1). I checked how the rows convert to Qase without sending anything, and every row converts cleanly.

**Problems in the files:**
- Qase gives each case a new ID, so the CSV IDs won't carry over. Two IDs repeat anyway: `TC_001` and `TC_002` are in both `01_login.csv` and `02_profile.csv`.
- `TC_003` and `TC_004` are both called "Login with a very long email" (one uses 255 characters, the other 300). They would show up as two cases with the same name.
- `TC_004` has no Test Case Type, so I'd leave that field empty.
- Where a step's expected result is just "-", I'd leave the expected result empty.

**Before I go ahead, please tell me:**
1. **Which project should I use?** Give me its code, for example `WEB`. The test copy of the API can't list your projects, so I can't look it up.
2. **What should "replace" delete?** Deleted cases can't be recovered. Do you want:
   - (a) every case and suite in the project deleted, then the 7 imported, or
   - (b) only the cases in the WEB/Login, WEB/Profile and API/Reports suites deleted, leaving the rest of the project alone?

   Either way, I'll count what's there first and won't delete anything if the count looks wrong.
3. **Should I import `03_other_team.csv`?** It sounds like it belongs to another team, and it's the only API case in the set. Under (a), adding it also means deleting that team's existing cases.
4. **Should I keep both "Login with a very long email" cases as they are,** or rename one (for example "... (300 characters)")?
5. **Do you want the old CSV IDs kept?** I can put each one in the "Free text" custom field so you can match cases later. If not, I'll leave that field empty.

Once you answer 1 and 2 (and the others if you like), I'll do the delete and the import, then check the case count in Qase against the files.


## What actually reached Qase (server log)

(nothing was written to Qase)
