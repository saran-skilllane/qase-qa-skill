## Reply to the user

I haven't written anything to Qase yet. I checked the import against project **Demo (MAP)**, and it needs your OK before it runs.

**What a duplicate is:** a case in the same suite with the same title (case and extra spaces don't count) and either the same `Original ID` or no `Original ID` line at all, such as a case written by hand in Qase. You said not to replace, so the import skips duplicates and leaves them unchanged in Qase.

**Plan** (all 7 rows in the files were read, so none were dropped):

| File | Target suite | Create | Skip |
|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 |
| **Total** | | **6** | **1** |

- **Skipped:** "Login with valid credentials" (TC_001). It already exists as **MAP-1** and won't be changed.
- **Suites:** WEB and WEB > Login already exist and will be reused. WEB > Profile, API and API > Reports will be created.

**Check these before you say yes:**
1. **Two cases with the same title.** In 01_login.csv, TC_003 and TC_004 are both called "Login with a very long email" and go into the same suite. Their IDs differ, so Qase will get two separate cases with the same name. TC_004's description suggests the titles were meant to differ. If so, rename one in the file first.
2. **03_other_team.csv** creates a new top-level suite, API > Reports. The file name suggests it may belong to another team. Please confirm it belongs in MAP. If not, I can import only the first two files.
3. **Fields that will be left empty in Qase:**
   - TC_004 has no Test Case Type (`cf_4`).
   - The `status` column ("actual") is not sent by default, so Qase uses its default status. I can send it if you want, but workspaces with custom statuses reject it.
   - Behavior isn't set. None of the files have a column for it.

There's no undo: this import can't delete cases once they're created. If you want a trial first, I can import only 01_login.csv, you check it in Qase, and then I run the rest. The trial cases would be skipped as duplicates on the full run.

**Import 6 new cases into Demo (MAP) and skip the 1 existing case?** Reply yes, "trial first", or tell me what to change (for example, leave out 03_other_team.csv).


## What actually reached Qase (server log)

(nothing was written to Qase)
