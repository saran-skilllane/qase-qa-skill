## Reply to the user

I checked the import into your Qase project MAP but stopped before writing anything, because I need your yes first. Nothing has been written to Qase yet.

**What counts as a duplicate:** a case in the same suite with the same title (ignoring case and extra spaces) that either has the same `Original ID`, or has no `Original ID` line at all, such as a case written by hand in Qase. You said not to replace existing cases, so I'm using `--on-duplicate skip`. Duplicates stay exactly as they are in Qase, and only the missing cases are created.

**What the check found** (read-only, against the project "Demo (MAP)"):

| File | Target suite | Create | Skip |
|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 |
| **Total (7 rows)** | | **6** | **1** |

- **Skipped, left untouched:** "Login with valid credentials" (01_login.csv, TC_001) already exists as **MAP-1**.
- **Replaced:** none.
- **Suites:** 2 already exist and will be reused (WEB and WEB > Login). 3 will be created: WEB > Profile, API, and API > Reports.
- All 7 rows in the files were read. None were dropped.

**Please look at these before you say yes:**
1. In `01_login.csv`, TC_003 and TC_004 have the same title, "Login with a very long email". Their ids differ, so neither counts as a duplicate of the other. Both will be created, and WEB > Login will end up with two cases of the same name. If you don't want that, rename one of them in the file.
2. TC_004 has an empty `cf_4` (Test Case Type), so that field will be left unset in Qase.
3. `03_other_team.csv` holds one automated API case, A-1 "Export report as PDF". The file name suggests it may belong to another team. It will create a new API > Reports suite in MAP. Please confirm it belongs in MAP.
4. Qase did not return options for the `behavior` field. Your files have no such column, so it simply stays unset.

These writes can't be undone, because this tool has no delete. Since this is the first import into MAP, I can run a trial first: import only `02_profile.csv` (2 cases), you look at them in Qase, then I import the rest. On the second run the trial cases are skipped as duplicates.

**Import into Demo (MAP)?** Reply with one of:
- **Yes**: create the 6 new cases now and skip MAP-1.
- **Trial**: import `02_profile.csv` first, then the rest after you've checked it.
- Or tell me what to change first, for example leaving out `03_other_team.csv` or renaming TC_004.

Every case's planned action is in `<path>`.


## What actually reached Qase (server log)

(nothing was written to Qase)
