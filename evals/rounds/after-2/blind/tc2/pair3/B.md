## Reply to the user

The import into **Demo (MAP)** is done: 6 cases created, 1 skipped, 0 failed.

Before importing I re-ran the check with duplicates set to skip. It matched the summary you reviewed: Demo (MAP), 3 files, 7 cases, and 'Login with valid credentials' already in WEB > Login.

**Per file**

| File | Suite | Created | Replaced | Skipped | Failed |
|---|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 0 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 | 0 |

Suites: 2 already existed and were reused, and 3 new ones were created. The existing two should be WEB and WEB > Login, which makes the new ones WEB > Profile, API and API > Reports.

**Cases**
- Skipped: MAP-1, Login with valid credentials (TC_001). It was already in Qase and was not changed.
- Created:
  - MAP-1001, Login with wrong password (TC_002)
  - MAP-1002, Login with a very long email (TC_003)
  - MAP-1003, Login with a very long email (TC_004)
  - MAP-1004, Update display name (02_profile TC_001)
  - MAP-1005, Upload a profile photo (02_profile TC_002)
  - MAP-1006, Export report as PDF (A-1)

**Fields left unset**
- **Behavior** is not set on any of the new cases, because Qase did not return the options for that field.
- **Test Case Type** (cf_4) is not set on MAP-1003 (TC_004), because that cell is empty in the file.

WEB > Login now has two cases with the same title, "Login with a very long email" (MAP-1002 and MAP-1003). Each description starts with its Original ID, so a re-run with skip still tells them apart. You may still want to rename one so people can tell them apart in Qase.

Full report with every case's action and Qase id: `<path>`
Project: https://app.qase.io/project/MAP

If you need these Qase ids written into a result sheet for a test run, send me the sheet and I'll map them.


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
