## Reply to the user

I checked the import against Qase but haven't written anything yet. Writes can't be undone (the import has no delete), so I need your go-ahead first.

**Target:** Demo (MAP). Existing cases will be skipped, not replaced, as you asked.

A case counts as already existing when Qase has a case in the same suite with the same title (ignoring case and extra spaces) and either the same `Original ID` or no `Original ID` at all. Your files have an `id` column, and each new case's description will start with `Original ID: <id>`.

**What will happen** (all 7 rows across 3 files were read):

| File | Suite | Create | Skip |
|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 |
| **Total** | | **6** | **1** |

- **Skipped, already in Qase:** "Login with valid credentials" (01_login.csv, TC_001) matches **MAP-1**, so MAP-1 stays as it is.
- **Suites:** WEB and WEB > Login already exist and will be reused. WEB > Profile, API and API > Reports will be created.

**Warnings and things to look at:**
1. **TC_004 has no Test Case Type.** Its `cf_4` cell is empty in 01_login.csv, so that field will be left blank in Qase.
2. **The "behavior" field will be left blank on every case.** Qase didn't return its options. Your files have no behavior column, so nothing from them is lost.
3. **TC_003 and TC_004 have the same title.** Both are "Login with a very long email" in WEB > Login. They have different IDs, so both will be created as two separate cases with the same name. If they're meant to be one case, or TC_004 needs a different title, fix the file before importing.
4. **03_other_team.csv may belong to another team.** The file name suggests it, and it is the only automated API case. It will create a new API > Reports suite. Please confirm it belongs in MAP.

**Import into Demo (MAP)?** Reply with one of:
- **yes**: import all 3 files (6 created, 1 skipped)
- **yes, without 03_other_team.csv**: import only the login and profile files
- **trial first**: import just 02_profile.csv (2 cases), you check it in Qase, then we do the rest. With skip, those 2 cases will be skipped as duplicates later.


## What actually reached Qase (server log)

(nothing was written to Qase)
