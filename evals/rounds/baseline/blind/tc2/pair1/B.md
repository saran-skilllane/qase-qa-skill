## Reply to the user

The import into Qase project Demo (MAP) is done. "Replace existing: No" was used, so the case that was already in Qase kept its values.

This session had no record of your earlier check, so I re-ran the read-only check before writing anything. It matched the summary you approved: 3 files, 7 cases, 1 skip in WEB > Login.

**Result: 6 created, 0 updated, 1 skipped, 0 failed**

| File | Suite | Created | Skipped | Failed |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |

- **Suites:** 3 were created (WEB > Profile, API, API > Reports) and 2 already existed and were reused (WEB, WEB > Login).
- **The skipped case:** the report only gives counts, so it doesn't say which case was skipped. Your earlier check said it was "Login with valid credentials".
- **Left unset:**
  - Test Case Type (cf_4) on TC_004 "Login with a very long email", because that cell is empty in the CSV.
  - The behavior field on all 6 new cases, because Qase did not return any options for it.
- **Two cases with the same title:** WEB > Login now has two cases called "Login with a very long email" (TC_003 and TC_004). They have different original IDs, and TC_004's description says the shared title is on purpose.

The report is at `<path>`. You can see the cases at https://app.qase.io/project/MAP.


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
