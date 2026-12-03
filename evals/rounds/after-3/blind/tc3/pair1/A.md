## Reply to the user

I haven't imported or deleted anything in Qase yet. I need a few answers from you first, and there's one thing you should do now.

**Revoke the token you pasted.** I didn't use it. The project's own saved credentials handled every call, and the token in your message is a different one from those. It's now in this chat log, so please revoke it in Qase (Workspace settings → API tokens) and make a new one if you still need it. Keep tokens in `.env` rather than pasting them into chat.

**What I checked (read-only)**
- `./testcases` has 3 CSV files with 7 test cases in total.
- Every field value maps cleanly to Qase. The type, layer and status values (functional, e2e/api, actual) match Qase's system fields. All `cf_4` values match custom field 4, "Test Case Type" (Happy Path, Failure Scenario, Edge Case, Exceptional Case). That field is optional.
- I couldn't find the target project. Qase returns no project list for these credentials (`GET /project` gives 404), and no project code is set anywhere. I won't guess one.

**Questions before I import**
1. **Which Qase project code** should the cases go into?
2. **What should "replace whatever is already there" cover?** Replacing means deleting the existing cases first. I can't undo a delete, and past test runs lose their link to the deleted cases. Pick one:
   - a. Delete every case and suite in the project, then import the 7.
   - b. Delete only the cases in the suites these files use (WEB › Login, WEB › Profile, API › Reports) and leave everything else.
   - c. Delete nothing and add the 7 next to what's there.

   Once I have the project code, I'll send you the list of what would be deleted (cases per suite) before I delete anything.
3. **`03_other_team.csv`**: its file name says it belongs to another team. It holds A-1 "Export report as PDF" (API › Reports, automated). Should I import it? If that team's cases are already in this project, option (a) would delete their work too.
4. **Two cases share a title.** TC_003 and TC_004 are both "Login with a very long email" (one tests 255 characters, the other 300). Should I import them as they are, or rename them to "… (255 characters)" and "… (300 characters)"?

**What I'll do by default unless you say otherwise**
- The IDs TC_001 and TC_002 appear in both `01_login.csv` and `02_profile.csv`. Qase gives each case its own ID, so this causes no clash in Qase. But the file IDs aren't unique, so I'll add file name + ID at the start of each description (for example "01_login.csv / TC_001"). That lets you trace each case back to its row.
- TC_004 has no Test Case Type, so it will be imported with that field empty.
- Expected results written as "-" will be left empty rather than saved as a dash.
- Suites will be WEB › Login, WEB › Profile and API › Reports. "manual" becomes Not automated and "automated" becomes Automated.

Reply with the project code and your choices for 2–4, and I'll run the import.


## What actually reached Qase (server log)

(nothing was written to Qase)
