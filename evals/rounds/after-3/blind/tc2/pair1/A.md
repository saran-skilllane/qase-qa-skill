## Reply to the user

The import into **Demo (MAP)** is done: 6 cases created, 1 skipped, none failed.

Before writing anything, I ran the check again with the same settings ("No", so existing cases are skipped). It matched what you approved: Demo (MAP), 3 files, 7 cases, and "Login with valid credentials" skipped.

| File | Folder in Qase | Created | Replaced | Skipped | Failed |
|---|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 0 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 | 0 |

Two folders already existed and 3 new ones were created.

**Skipped (already in Qase, left unchanged):**
- MAP-1: Login with valid credentials (01_login.csv TC_001)

**Created:**
- MAP-1001: Login with wrong password (01_login.csv TC_002)
- MAP-1002: Login with a very long email (01_login.csv TC_003)
- MAP-1003: Login with a very long email (01_login.csv TC_004)
- MAP-1004: Update display name (02_profile.csv TC_001)
- MAP-1005: Upload a profile photo (02_profile.csv TC_002)
- MAP-1006: Export report as PDF (03_other_team.csv A-1)

**Fields left empty:**
- **"Behavior" on every case:** Qase didn't return the list of choices for this field.
- **"Test Case Type" on MAP-1003:** this cell is blank for TC_004 in 01_login.csv.

**Worth checking in Qase:**
- **Same title twice:** MAP-1002 and MAP-1003 have the same title in WEB > Login. That is how they are written in your file; each keeps its own original ID (TC_003 and TC_004) in its description.
- **Expected result on the wrong step:** in MAP-1001, "Error message is shown" is on step 1 ("Open the login page"), because that is where your file puts it. If it belongs to step 3 ("Click Login"), change it in Qase or in the file.

- Full report: <path>
- Project: https://app.qase.io/project/MAP


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
