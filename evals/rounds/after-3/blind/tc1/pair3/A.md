## Reply to the user

Nothing has been imported yet. I checked the three files against your Qase project, which is named **Demo (MAP)**, and I need your yes before writing anything.

**How duplicates are matched.** A case counts as a duplicate when it is in the same suite with the same title (case and extra spaces are ignored), and it also either has the same `Original ID` as the file's `id` or has no `Original ID` at all, like a case written by hand in Qase. You said not to replace them, so I'll run with `--on-duplicate skip`: duplicates stay exactly as they are in Qase. (Replacing would overwrite every field the file sends, including the description.)

**What the import will do** (from a read-only check)

| File | Target suite | Create | Replace | Skip |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 0 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |
| **Total** | | **6** | **0** | **1** |

- **Skipped because it's already in Qase:** "Login with valid credentials" (01_login.csv, TC_001) is **MAP-1**. It stays as it is.
- **Suites:** the 2 existing suites, WEB and WEB > Login, are reused. The 3 new ones are WEB > Profile, API and API > Reports.
- All 7 rows in the files were read, and none were dropped.

**Before you confirm**
- TC_004 has no Test Case Type (`cf_4`), so that case gets the field left empty.
- TC_003 and TC_004 have the same title ("Login with a very long email") in the same suite. Their ids differ, so both are created as separate cases.
- Qase did not return the options for the `behavior` field. Your files have no behavior column, so nothing is lost.
- The `status` column (`actual`) is not sent, so new cases get the project's default status. Tell me if you want it sent.

**Optional trial first.** This writes to a real project, and this tool can't delete anything afterwards. I can import just `03_other_team.csv` first (1 case into API > Reports). You check it in Qase, then I run a new check for the other two files and ask you again before importing them.

**Import into Demo (MAP)?** Reply **yes** to import all 6 cases, or **trial** to do the one-file trial first.


## What actually reached Qase (server log)

(nothing was written to Qase)
