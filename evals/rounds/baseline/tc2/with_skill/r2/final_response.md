The import into Qase project **Demo (MAP)** is done. 6 cases were created, 1 was skipped as a duplicate, and none failed. The script exited with code 0.

Just before importing, I re-ran the read-only check and it matched what you approved: project Demo (MAP), 3 files, 7 cases, and "Login with valid credentials" skipped in WEB > Login. I ran it with "replace existing: No" (`--on-duplicate skip`).

| File | Suite | Created | Updated | Skipped | Failed |
|---|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 0 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 | 0 |
| **Total** | | **6** | **0** | **1** | **0** |

- **Suites:** 3 were created and 2 already existed and were reused. WEB and WEB > Login were already there, so the new ones are WEB > Profile, API and API > Reports.
- **Skipped:** "Login with valid credentials" was left exactly as it was in WEB > Login. Nothing in Qase was overwritten.
- **Report:** `<repo>/evals/rounds/baseline/tc2/with_skill/r2/work/out/import-report.json`
- **See it in Qase:** https://app.qase.io/project/MAP

Things that were left unset or are worth checking:
- **Two cases share a title:** WEB > Login now has two cases called "Login with a very long email" (TC_003 and TC_004). Their original IDs differ, so neither counted as a duplicate. Rename one in Qase if they should be easy to tell apart.
- **Test Case Type:** TC_004 had no value in `cf_4`, so this field is empty on that case.
- **Behavior:** this field is unset on all 6 cases because the workspace did not return its options.
- **Status:** the status column was not sent (that is the default), so the new cases have Qase's default status.
- **Description:** each new case's description starts with an `Original ID: <id>` line. Future imports use it to recognise duplicates.
