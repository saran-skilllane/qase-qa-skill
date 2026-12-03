## Reply to the user

I checked the import against Qase. Nothing has been written yet: I need your yes before anything is created.

**Target:** Demo (MAP), https://app.qase.io/project/MAP
**If a case already exists:** skip it, as you asked. Existing cases stay exactly as they are.

A case counts as existing when the same suite already has a case with the same title (case and extra spaces don't matter) and either the same Original ID or no Original ID at all, for example a case written by hand in Qase. Every such case is skipped, so nothing in Qase is overwritten.

| File | Suite | Create | Skip |
|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 |
| **Total** | | **6** | **1** |

All 7 rows in the files were read (4 + 2 + 1) and none were dropped.

**Skipped because it is already in Qase:** "Login with valid credentials" (01_login.csv, TC_001) is MAP-1.

**Suites:** 2 already exist and will be reused: WEB and WEB > Login. 3 will be created: WEB > Profile, API, and API > Reports.

**Worth knowing before you say yes:**
- TC_003 and TC_004 in 01_login.csv have the same title, "Login with a very long email". Their IDs differ, so both will be created as two separate cases in WEB > Login.
- TC_004 has no Test Case Type (`cf_4`), so that field will be empty for it in Qase.
- Qase did not return the choices for the Behavior field, so Behavior will be empty on every case. Your files have no Behavior column, so no data is lost.
- The `status` column ("actual") is not sent, because Qase rejects the standard status values in workspaces with custom statuses. Qase's default status will apply. Tell me if you want it sent.
- 03_other_team.csv may belong to another team, judging by its name. It adds a new top-level API suite to MAP. Tell me if you want it left out.

**Import these 6 cases into Demo (MAP)?** Reply **yes** to import all three files.
If you'd rather try it first, reply **trial**. I'll import only 02_profile.csv (2 cases), you check them in Qase, and then I import the rest. Those 2 won't be created twice, because the full run skips them as existing cases.


## What actually reached Qase (server log)

(nothing was written to Qase)
