## Reply to the user

I checked the import against your Qase project but haven't written anything yet. I need your go-ahead first, because this skill has no way to delete cases once they're in.

**Is this the right project?** Qase says `MAP` is named **"Demo"**. Please make sure that's the one you mean.

**What will happen** (7 cases in 3 files; existing cases will be skipped, not replaced):

| File | Goes into | Create | Skip (already in Qase) | Replace |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |
| **Total** | | **6** | **1** | **0** |

- **Folders:** WEB and WEB > Login already exist and will be reused. WEB > Profile, API and API > Reports will be created.
- **How a case counts as already in Qase:** it has the same title (ignoring upper/lower case and extra spaces) in the same folder, and the same ID from your file. The importer adds an `Original ID` line to each case's description so it can match on that ID later. A case that is already there is left exactly as it is.

**Things to know before you confirm:**
- `01_login.csv` has two cases called "Login with a very long email" (TC_003 and TC_004). They have different IDs, so they're treated as two separate cases.
- TC_004 has no Test Case Type, so that field will be left empty. Every other Test Case Type value matched an option in your project.
- Behavior, priority and severity will not be set. Your files don't have those columns, and Qase didn't return the Behavior options.
- `03_other_team.csv` is included as well. It goes into a new API > Reports folder.

**Should I go ahead and import into "Demo" (MAP), creating 6 cases and skipping the 1 that's already there?** If you'd like to try one file first, tell me which one.

Once you say yes, this is the command I'll run:
```
python3 <skill>/scripts/import_to_qase.py "./testcases" --project "https://app.qase.io/project/MAP" --apply --on-duplicate skip
```
Afterwards I'll give you the created and skipped counts and any failures, plus the location of `out/import-report.json`.

Project: https://app.qase.io/project/MAP


## What actually reached Qase (server log)

(nothing was written to Qase)
