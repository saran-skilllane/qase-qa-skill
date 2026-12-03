## Reply to the user

Nothing is in Qase yet. The read-only check passed: 6 test cases will be created and 1 that already exists will be skipped. I need your go-ahead before writing, because this tool can't undo or delete what it writes.

**Project:** **Demo (MAP)**: https://app.qase.io/project/MAP
**Duplicate policy:** skip. A test case that already exists in Qase keeps its current values.

A case counts as already existing when it has the same title (ignoring case and extra spaces) in the same suite, and the same id from the CSV `id` column.

| File | Qase suite | Create | Skip (already in Qase) |
|---|---|---|---|
| 01_login.csv | WEB > Login | 3 | 1 |
| 02_profile.csv | WEB > Profile | 2 | 0 |
| 03_other_team.csv | API > Reports | 1 | 0 |
| **Total** | | **6** | **1** |

- **Suites:** WEB and WEB > Login already exist and will be reused. WEB > Profile, API and API > Reports will be created.
- **Test Case Type:** every label matches the options in MAP. TC_004 has no value in the file, so its field stays empty in Qase.
- **TC_003 and TC_004:** both are titled "Login with a very long email". They have different ids, so they become two separate cases.
- **Skipped case:** the check doesn't say which login case already exists.

**Before I import, please confirm:**

1. Import into **Demo (MAP)** with existing cases skipped (6 created, 1 skipped)?
2. The file name `03_other_team.csv` suggests it may belong to another team. It holds 1 automated API case, "Export report as PDF", and would create a new API > Reports suite. Should I include it or leave it out?

Once you confirm, I'll run:

```
python3 <path> "./testcases" --project "https://app.qase.io/project/MAP" --apply --on-duplicate skip
```

If you leave `03_other_team.csv` out, I'll run the command once with `--only 01_login` and once with `--only 02_profile`. The results will be saved to `out/import-report.json` and I'll report the final numbers.


## What actually reached Qase (server log)

(nothing was written to Qase)
