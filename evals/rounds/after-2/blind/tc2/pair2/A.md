## Reply to the user

The import into **Demo (MAP)** is done. 6 cases were created, 1 was skipped and none failed. The duplicate setting was No, so existing cases were skipped, not replaced.

Before writing anything I ran the check again. It still matched the summary you approved: Demo, 3 files, 7 cases, and 'Login with valid credentials' already in WEB > Login.

| File | Suite | Created | Skipped | Failed |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |

The import created 3 new suites and reused 2 that already existed.

**Cases**
- Skipped: MAP-1 'Login with valid credentials' (01_login.csv TC_001). It was already in Qase and was not changed.
- Created:
  - MAP-1001 'Login with wrong password' (TC_002)
  - MAP-1002 'Login with a very long email' (TC_003)
  - MAP-1003 'Login with a very long email' (TC_004)
  - MAP-1004 'Update display name' (02_profile.csv TC_001)
  - MAP-1005 'Upload a profile photo' (02_profile.csv TC_002)
  - MAP-1006 'Export report as PDF' (03_other_team.csv A-1)

**Fields left empty**
- **Behavior:** empty on every new case, because Qase didn't return the options for that field.
- **Test Case Type (cf_4):** empty on MAP-1003, because that cell is blank in the file for TC_004.
- **Status:** the file's `status` column ("actual") was not sent, so the new cases have Qase's default status.

**Worth knowing:** MAP-1002 and MAP-1003 have the same title in WEB > Login. Your file has them that way too: TC_004's description says it is a different case. Qase tells them apart by the `Original ID` line in the description.

The full report, with every case's action and Qase id, is at `<path>`. You can open the project at https://app.qase.io/project/MAP.

I can also write these Qase ids into a result sheet for test runs if you need them there.


## What actually reached Qase (server log)

- POST /v1/suite/MAP: {"title": "API"}
- POST /v1/suite/MAP: {"title": "Reports", "parent_id": 101}
- POST /v1/suite/MAP: {"title": "Profile", "parent_id": 1}
- POST /v1/case/MAP/bulk: Login with wrong password; Login with a very long email; Login with a very long email
- POST /v1/case/MAP/bulk: Update display name; Upload a profile photo
- POST /v1/case/MAP/bulk: Export report as PDF
