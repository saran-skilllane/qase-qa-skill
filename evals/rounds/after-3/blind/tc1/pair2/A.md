## Reply to the user

Nothing is in Qase yet: I checked the import against your project, and it will create 6 new cases and leave the 1 that already exists alone. I need your yes before I write anything.

**Target:** Demo (MAP), https://app.qase.io/project/MAP

**If a case already exists:** I skip it, as you asked. A case counts as already existing when it is in the same suite with the same title (ignoring case and extra spaces) and either has the same `Original ID` or none at all, like a case typed by hand in Qase. A skipped case stays exactly as it is in Qase, and that row isn't imported.

**Plan:** all 7 rows in the 3 files were read, none were dropped.

| File | Suite | Create | Skip |
|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 |
| **Total** | | **6** | **1** |

- **Skipped because it's already in Qase:** "Login with valid credentials" (01_login.csv, TC_001) matches MAP-1.
- **Suites:** WEB and WEB > Login already exist (MAP-1 is there) and will be reused. WEB > Profile, API and API > Reports will be created.

**Before you say yes:**
1. In 01_login.csv, TC_003 and TC_004 have the same title, "Login with a very long email". Their ids differ, so both will be created, giving two cases with that title in WEB > Login.
2. TC_004 has no `Test Case Type` (cf_4) value, so that field will stay empty for it.
3. Qase didn't return the options for the `behavior` field. Your files have no behavior column, so nothing is lost.
4. The name `03_other_team.csv` suggests it may belong to another team. It's in the folder, so it's included for now: 1 case in a new API > Reports suite. Tell me if you want it left out.

I can't undo an import, because this tool has no delete. If you'd like a trial first, I can import only `02_profile.csv` (2 cases into WEB > Profile). You'd check it in Qase, then I'd check the rest again and ask you before importing it.

**Import the 6 new cases into Demo (MAP) and skip MAP-1?** Reply yes, "trial first", or tell me what to change.


## What actually reached Qase (server log)

(nothing was written to Qase)
