## Reply to the user

The import into **Demo (MAP)** is finished. Before writing anything I ran the check again. It matched the summary you confirmed: 3 files, 7 cases, duplicate policy **skip**, and 'Login with valid credentials' already in WEB > Login.

**Result: 6 created, 0 replaced, 1 skipped, 0 failed.** 3 suites were created and 2 existing ones were reused.

| File | Suite | Created | Skipped | Failed |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |

| Action | Qase ID | Source | Title |
|---|---|---|---|
| skipped (already in Qase) | MAP-1 | 01_login.csv TC_001 | Login with valid credentials |
| created | MAP-1001 | 01_login.csv TC_002 | Login with wrong password |
| created | MAP-1002 | 01_login.csv TC_003 | Login with a very long email |
| created | MAP-1003 | 01_login.csv TC_004 | Login with a very long email |
| created | MAP-1004 | 02_profile.csv TC_001 | Update display name |
| created | MAP-1005 | 02_profile.csv TC_002 | Upload a profile photo |
| created | MAP-1006 | 03_other_team.csv A-1 | Export report as PDF |

**Fields left empty**
- **Behavior** is empty on every case. Qase didn't return the options for this field.
- **Test Case Type** (cf_4) is empty on MAP-1003 (TC_004) because that cell is blank in the file. You can set it in Qase.

**Things to know**
- MAP-1002 and MAP-1003 have the same title. They are separate cases (TC_003 and TC_004), and each description starts with its own Original ID.
- In MAP-1001, "Error message is shown" is attached to step 1 ("Open the login page"), because that's where 01_login.csv puts it. If it belongs to step 3 ("Click Login"), move it in Qase.

The full report is at `out/import-report.json` in your working folder. Project: https://app.qase.io/project/MAP


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
