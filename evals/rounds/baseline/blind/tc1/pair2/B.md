## Reply to the user

I haven't imported anything yet. I checked the import against your Qase project, and it's ready to run once you confirm the plan below. Writing to Qase can't be undone from here, so I'm asking first.

**Project:** **Demo** (code MAP, https://app.qase.io/project/MAP). Please check that's the one you mean.
**Existing test cases:** kept as they are and skipped. A case counts as existing when its title (ignoring case and extra spaces) matches one in the same folder, and its `Original ID` matches too.

**Plan:** 7 test cases in 3 files. 6 will be created, 1 skipped, 0 replaced.

| File | Folder in Qase | Create | Skip |
|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 |

- **Skipped:** TC_001 "Login with valid credentials" is already in Qase as MAP-1, with the same `Original ID: TC_001`. It stays exactly as it is.
- **Folders:** WEB and WEB > Login already exist and will be reused. WEB > Profile, API and API > Reports will be created.
- **Test Case Type (`cf_4`):** every label matches an option in this project. TC_004 in `01_login.csv` has no value, so its field will show "Empty value".
- **Same title twice:** TC_003 and TC_004 in `01_login.csv` are both called "Login with a very long email" and go in the same folder. They have different steps, so both will be created, and Qase will show two cases with the same name. The `Original ID` line keeps them apart on later imports.
- **Left unset:** the `status` column isn't sent, so Qase uses its default status. Behavior is also left empty; the files have no column for it anyway.
- Each case's description gets an `Original ID: <id>` line at the top. That is how re-running the import later skips what's already there.

**Questions:**
1. Should I go ahead and import into **Demo (MAP)** using the plan above (create 6, skip 1, replace nothing)?
2. `03_other_team.csv` looks like it might belong to another team. Should it go into MAP too (it would create a new folder, API > Reports), or should I leave it out?

Once you confirm, I'll run:
```
python3 <skill>/scripts/import_to_qase.py "./testcases" --project "https://app.qase.io/project/MAP" --apply --on-duplicate skip
```
Then I'll report the results and where `out/import-report.json` is saved.


## What actually reached Qase (server log)

(nothing was written to Qase)
