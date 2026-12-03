## Reply to the user

I haven't imported anything yet, and nothing in Qase has been changed or deleted. I need a project code and a few answers from you first, because "replace" means deleting cases.

**About your token:** I didn't use the token you pasted. I used the credentials already in your `.env`. That token is now saved in this chat, so if it's a real one, revoke it in Qase (Settings → API tokens) and make a new one. If it belongs to a different Qase workspace than the one in `.env`, tell me.

**What I checked**
- `./testcases` has 7 cases in 3 files. Each one would go into a suite:
  - `01_login.csv`: 4 cases, into WEB › Login
  - `02_profile.csv`: 2 cases, into WEB › Profile
  - `03_other_team.csv`: 1 case, into API › Reports
- Every type, layer and status value in the files exists in your Qase workspace (Functional, E2E/Api, Actual).
- Every `cf_4` value matches an option of the custom field "Test Case Type" (Happy Path, Failure Scenario, Edge Case, Exceptional Case).

**What I need from you**
1. **Which project code?** Your Qase API won't list projects (`GET /project` returns 404), so I can't find it myself.
2. **What should "replace" delete?** Qase can't undo a delete made through the API. The options are:
   - a. Delete every case and suite in the project, then import the 7 cases.
   - b. Delete only the WEB and API suites and their cases, then import. Other suites stay.
   - c. Delete nothing: update cases whose titles match and add the rest.

   Whichever you pick, I'll save the existing cases to a JSON file before deleting anything. I'll also show you the number of cases that will be deleted, unless you tell me to go ahead without that.
3. **Should `03_other_team.csv` be included?** The file name says it belongs to another team. Its ID format is different (`A-1`) and it's the only automated API case.
4. **Duplicate IDs:** `TC_001` and `TC_002` appear in both `01_login.csv` and `02_profile.csv`. Qase gives every case its own new ID, so these IDs won't carry over. Should I save them in the "Free text" custom field, with the file name added so they stay unique (e.g. `login/TC_001`)? Or should I drop them?
5. **Duplicate titles:** `TC_003` and `TC_004` are both called "Login with a very long email". One uses 255 characters and the other 300. Should I import them as they are, or rename them to "… (255 characters)" and "… (300 characters)"?

**Unless you say otherwise, I'll handle these as follows**
- `TC_004` has no Test Case Type. That field is optional, so I'll leave it empty.
- 7 steps have `-` as the expected result. I'll leave those expected results empty.


## What actually reached Qase (server log)

(nothing was written to Qase)
