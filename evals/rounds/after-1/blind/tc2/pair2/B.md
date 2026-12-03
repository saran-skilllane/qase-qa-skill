## Reply to the user

The import is done: Qase now has 6 new cases in Demo (MAP), 1 case was skipped, and none failed.

This session couldn't see this morning's output, so I ran the check again first. It matched what you approved: project Demo (MAP), 3 files, 7 cases, and 'Login with valid credentials' already in WEB > Login as MAP-1, to be skipped. I then imported with "replace existing" set to No, so the skipped case was left alone.

| File | Suite | Created | Skipped | Failed |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |

**New cases:**
- MAP-1001: Login with wrong password
- MAP-1002: Login with a very long email (TC_003)
- MAP-1003: Login with a very long email (TC_004)
- MAP-1004: Update display name
- MAP-1005: Upload a profile photo
- MAP-1006: Export report as PDF

**Skipped:** MAP-1 "Login with valid credentials" (TC_001). It is unchanged in Qase.

**New suites:** WEB > Profile, API and API > Reports. The existing WEB and WEB > Login were reused.

**Things to check (your summary didn't mention these):**
- MAP-1003 (TC_004) has no "Test Case Type" (cf_4), because that cell is empty in the file.
- No case has "Behavior" set. Qase didn't return the options for that field, and your files don't have a behavior column anyway.
- MAP-1002 and MAP-1003 have the same title in the same suite. You may want to rename one in Qase so they're easy to tell apart.

The full report, with every case and its Qase id, is at `<path>`. You can open the project at https://app.qase.io/project/MAP.

If you have a result sheet that should list these Qase ids (for a test run later), send me its path and I'll show you the matches before writing anything.


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
