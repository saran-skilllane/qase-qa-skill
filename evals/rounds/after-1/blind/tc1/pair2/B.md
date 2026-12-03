## Reply to the user

I've checked the import against Qase but haven't written anything yet. I need your OK on the plan below first.

**Target:** Demo (MAP), https://app.qase.io/project/MAP

**Duplicate policy:** No. Cases that already exist are skipped and left as they are (`--on-duplicate skip`).
- A duplicate is a case in the same suite with the same title (ignoring case and extra spaces) and either the same Original ID or no Original ID line at all, for example a case written by hand in Qase.
- Yes would have overwritten those cases with the file's fields. With No, they aren't touched.

**Plan from the read-only check:** create 6, skip 1, replace 0.

| File | Suite | Rows | Create | Skip |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 4 | 3 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 2 | 0 |
| 03_other_team.csv | API > Reports | 1 | 1 | 0 |

- **Skipped:** "Login with valid credentials" (01_login.csv, TC_001) is already in Qase as **MAP-1**. It stays as it is, so nothing from that row will reach Qase.
- **Suites:** WEB and WEB > Login already exist and will be reused. WEB > Profile, API and API > Reports will be created.
- All 7 rows in the files were read. None were dropped.

**Please look at these before you say yes:**
1. In 01_login.csv, TC_003 and TC_004 have the same title, "Login with a very long email", in the same suite. TC_004's description says "Same title as TC_003, different case", but the two titles are identical. They have different IDs, so both will be created and Qase will have two cases with the same name. If TC_004 should have a different title, please fix it in the file first.
2. TC_004 has no Test Case Type (cf_4), so that field will be empty in Qase.
3. 03_other_team.csv looks like it may belong to another team. It adds a new top-level suite, API > Reports, with one automated case. Should I include it?
4. Two fields won't be sent:
   - **Status:** Qase will use its default status. I can send your `status` column with `--send-status` if you want it.
   - **Behavior:** your files have no column for it, and Qase didn't return its options.

I can't undo writes from here because the import has no delete. If you like, I can start with one file (for example 02_profile.csv) so you can check it in Qase, then import the rest. The trial cases will be skipped as duplicates on the full run.

**Import 6 cases into Demo (MAP) and skip MAP-1?** Please also tell me whether to keep 03_other_team.csv and whether you want to fix TC_004's title first.


## What actually reached Qase (server log)

(nothing was written to Qase)
