## Reply to the user

The import into **Demo (MAP)** is done, with duplicates set to skip: 6 created, 0 replaced, 1 skipped, 0 failed.

Before writing anything I ran the same check again. It still matched what you approved: Demo, 3 files, 7 cases, and 'Login with valid credentials' skipped as MAP-1. The 7 cases also match the 7 rows in your files, so no rows were dropped.

| File | Suite | Created | Replaced | Skipped | Failed |
|---|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 0 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 | 0 |

WEB and WEB > Login already existed and were reused. Three new suites were created: WEB > Profile, API and API > Reports.

**Skipped:** 'Login with valid credentials' (TC_001) already exists as MAP-1 and was not changed.

**Created:**
- MAP-1001: Login with wrong password (TC_002)
- MAP-1002: Login with a very long email (TC_003)
- MAP-1003: Login with a very long email (TC_004)
- MAP-1004: Update display name (02_profile TC_001)
- MAP-1005: Upload a profile photo (02_profile TC_002)
- MAP-1006: Export report as PDF (A-1)

**Fields left unset:**
- **Behavior on all 6 new cases:** Qase did not return the options for that field.
- **Test Case Type (cf_4) on MAP-1003 (TC_004):** that cell is empty in 01_login.csv. You can set it in Qase.

**Same title twice:** MAP-1002 and MAP-1003 now have the same title in WEB > Login. Your file says this is on purpose ("Same title as TC_003, different case"), so I left both. You may want to rename one so testers can tell them apart.

- Report: <path>
- Project: https://app.qase.io/project/MAP

If a result sheet needs these Qase ids for a test run, I can map them in next.


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
