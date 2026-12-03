## Reply to the user

I checked the import against Qase, but I haven't written anything yet. I need your go-ahead before I import.

**Target:** Demo (MAP), https://app.qase.io/project/MAP
**If a case already exists:** skip it. Your "do not replace" is passed as `--on-duplicate skip`.
A case counts as already existing when Qase has one in the same suite with the same title (case and extra spaces ignored), and that case has either the same `Original ID` as the file row or no `Original ID` at all, such as a case written by hand. With skip, the case in Qase is left as it is and that file row is not imported.

**Plan from the read-only check: 6 to create, 0 to replace, 1 to skip**

| File | Target suite | Create | Skip |
|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 |

- **Skipped because it's already in Qase:** "Login with valid credentials" (01_login.csv, TC_001) is MAP-1.
- **Suites:** 2 existing suites are reused and 3 are created. From the check, the existing ones look like WEB and WEB > Login, and the new ones are WEB > Profile, API and API > Reports.
- All 7 rows in the files are in the plan. No rows were dropped.

**Fields that will stay empty**
- `behavior`: Qase didn't return the options for this field, so it stays empty on every case. Your files have no behavior column anyway.
- `cf_4` (Test Case Type) is blank for TC_004 "Login with a very long email", so that field stays empty on that case.
- The `status` column ("actual") isn't sent, so Qase gives new cases its default status.

**Two things to confirm**
1. TC_003 and TC_004 in 01_login.csv have the same title, "Login with a very long email", in the same suite. Their IDs are different, so both will be created as two cases with the same title. The file's description for TC_004 suggests this is on purpose. If it isn't, rename one of them in the file first.
2. The name 03_other_team.csv suggests it belongs to another team. It creates a new top-level suite, API > Reports, holding one automated API case: "Export report as PDF" (A-1). Should it be part of this import?

The script has no delete, so it can't undo an import. Since this is your first import into MAP, I can do a trial with 01_login.csv only. You check it in Qase, and then I import the rest. On the second run, the trial cases are skipped as existing cases.

**Import into Demo (MAP)?** Reply with one of these:
- **yes**: import all 3 files
- **yes, without 03_other_team.csv**
- **trial first**: import 01_login.csv only


## What actually reached Qase (server log)

(nothing was written to Qase)
