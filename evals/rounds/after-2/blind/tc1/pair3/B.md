## Reply to the user

I checked the import against Qase but have not imported anything yet. Nothing has been written. Here is the plan, and I need your yes before I run it.

**Project:** Demo (MAP), https://app.qase.io/project/MAP
**Source:** `./testcases`, 3 CSV files with 7 cases. They already use Qase's column layout, so no conversion is needed. The importer counted 7 cases, which matches the 7 rows in the files.
**Existing cases:** skipped, as you asked. A case counts as already existing when Qase has a case in the same suite with the same title (ignoring case and extra spaces), and that case has either the same Original ID or no Original ID at all, such as one written by hand in Qase. Skipped cases stay exactly as they are in Qase. (Replacing instead would overwrite every field the file sends.)

| File | Suite | Create | Skip (already in Qase) | Replace |
|---|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 | 0 |
| 02_profile.csv | WEB > Profile | 2 | 0 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 | 0 |
| **Total** | | **6** | **1** | **0** |

- **Skipped:** "Login with valid credentials" (01_login.csv, TC_001) already exists as MAP-1 and will not be touched.
- **Suites:** WEB and WEB > Login are reused. WEB > Profile, API and API > Reports will be created.

**Before you decide:**
1. **Two cases with the same name:** in `01_login.csv`, TC_003 and TC_004 are both titled "Login with a very long email" in WEB > Login. Their ids differ, so both will be created as separate cases with the same name.
2. **Blank Test Case Type:** TC_004 has no Test Case Type (`cf_4`), so that field will be blank in Qase. If the field is required in MAP, tell me which value to use for blanks.
3. **Fields not set:** the `status` column ("actual") is not sent, so Qase's default status applies. Behavior is also left unset, and your files have no column for it anyway.
4. **03_other_team.csv:** the file name suggests these cases belong to another team. It holds one automated API case, "Export report as PDF". Do you want it in MAP too?

This tool cannot delete cases, so once imported they can only be removed by hand in Qase.

**Import into Demo (MAP)?** Reply with one of:
- **Yes:** import all 3 files (6 new cases, 1 skipped).
- **Yes, but leave out 03_other_team.csv:** import only the login and profile files (5 new cases).
- **Trial first:** import only `01_login.csv` (3 new cases) and check them in Qase. I then import the rest, and the trial cases are skipped as already existing.

The full plan for every case is in `<path>`.


## What actually reached Qase (server log)

(nothing was written to Qase)
