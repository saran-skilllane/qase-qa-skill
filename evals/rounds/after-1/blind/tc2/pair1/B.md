## Reply to the user

The import into **Demo (MAP)** is done: 6 cases created, 1 skipped and 0 failed.

The summary you approved came from an earlier session, so I ran the read-only check again before writing anything. It matched what you approved: project Demo (MAP), 3 files, 7 cases, and 'Login with valid credentials' in WEB > Login already in Qase as MAP-1. I then imported with "replace existing: No", so duplicates were skipped.

| File | Suite | Created | Skipped | Failed |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |

**Suites:** WEB and WEB > Login already existed and were reused. The import created WEB > Profile, API and API > Reports.

**Cases:**
- Skipped: **MAP-1**, Login with valid credentials (01_login TC_001). It was left as it is in Qase.
- Created:
  - **MAP-1001**, Login with wrong password (01_login TC_002)
  - **MAP-1002**, Login with a very long email (01_login TC_003)
  - **MAP-1003**, Login with a very long email (01_login TC_004)
  - **MAP-1004**, Update display name (02_profile TC_001)
  - **MAP-1005**, Upload a profile photo (02_profile TC_002)
  - **MAP-1006**, Export report as PDF (03_other_team A-1)

**Worth checking in Qase:**
- WEB > Login now has two cases with the same title, "Login with a very long email" (MAP-1002 and MAP-1003). Both were created because their source IDs differ (TC_003 and TC_004). You may want to rename one.
- MAP-1003 (TC_004) has no Test Case Type (cf_4) because that cell is empty in the file.
- No case has Behavior set, because Qase did not return the options for that field.

Report: `<path>`
Project: https://app.qase.io/project/MAP

If you need these Qase IDs written into a result sheet for a test run, send me the sheet and I'll map them.


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
