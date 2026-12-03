## Reply to the user

The import into **Demo (MAP)** is done. Nothing failed.

Before writing anything I ran the read-only check again. It matched the summary you confirmed: 3 files, 7 cases, duplicate policy **No** (skip), and the only skip was 'Login with valid credentials' in WEB > Login. So I went ahead with the import.

**Result: 6 created, 0 replaced, 1 skipped, 0 failed.** 2 existing suites were reused and 3 new ones were created.

| File | Suite | Created | Skipped | Failed |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |

| Qase ID | Action | Source | Title |
|---|---|---|---|
| MAP-1 | skipped (already in Qase, left untouched) | 01_login.csv TC_001 | Login with valid credentials |
| MAP-1001 | created | 01_login.csv TC_002 | Login with wrong password |
| MAP-1002 | created | 01_login.csv TC_003 | Login with a very long email |
| MAP-1003 | created | 01_login.csv TC_004 | Login with a very long email |
| MAP-1004 | created | 02_profile.csv TC_001 | Update display name |
| MAP-1005 | created | 02_profile.csv TC_002 | Upload a profile photo |
| MAP-1006 | created | 03_other_team.csv A-1 | Export report as PDF |

**Fields left unset:**
- **Behavior:** empty on every case. Qase did not return the options for this field, so the script left it blank.
- **Test Case Type (cf_4):** empty on MAP-1003 (TC_004), because its cell in the file is empty. You can set it in Qase if you need it.
- **Status:** the file's `status` column was not sent, so Qase gave the new cases its default status.

**Worth checking:** MAP-1002 and MAP-1003 have the same title, "Login with a very long email". The file gives them different IDs (TC_003 and TC_004), so the script treats them as two separate cases. It's easier to tell them apart in Qase if you rename one.

- Full report: `<path>`
- Project: https://app.qase.io/project/MAP

If you plan to create a test run next, I can write these Qase IDs into your result sheet. Just send me the sheet.


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
