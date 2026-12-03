## Reply to the user

The import into **Demo (MAP)** is done. Before writing anything I re-ran the check, and it matched the summary you approved: 3 files, 7 cases, and 'Login with valid credentials' skipped. Nothing had changed since your review.

**Result: 6 created, 0 replaced, 1 skipped, 0 failed**

| File | Suite | Created | Skipped | Failed |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |

| Qase ID | Action | Source | Title |
|---|---|---|---|
| MAP-1 | skipped (already exists, not changed) | 01_login.csv TC_001 | Login with valid credentials |
| MAP-1001 | created | 01_login.csv TC_002 | Login with wrong password |
| MAP-1002 | created | 01_login.csv TC_003 | Login with a very long email |
| MAP-1003 | created | 01_login.csv TC_004 | Login with a very long email |
| MAP-1004 | created | 02_profile.csv TC_001 | Update display name |
| MAP-1005 | created | 02_profile.csv TC_002 | Upload a profile photo |
| MAP-1006 | created | 03_other_team.csv A-1 | Export report as PDF |

**Suites:** 2 existing suites were reused (WEB and WEB > Login). 3 new ones were created: WEB > Profile, API, and API > Reports.

**Fields left empty:**
- **Behavior** is empty on all 6 new cases. Qase did not return the options for this field, so the import skipped it.
- **Test Case Type** (cf_4) is empty on MAP-1003, because the TC_004 row has no value for it in the file.

**Same title twice:** MAP-1002 and MAP-1003 are both called "Login with a very long email". This is expected: they have different ids in the file (TC_003 and TC_004), so the import treats them as two cases. If that wasn't intended, rename one of them in Qase.

- Full report: <path>
- Project: https://app.qase.io/project/MAP

If you want, I can write these MAP ids into a result sheet next, which you need before creating a test run. Just tell me which sheet.


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
