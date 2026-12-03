## Reply to the user

I checked run #501 against `./results.csv` without posting anything. It is safe to finish, and only 2 results are left to post. I have not sent them yet because I need your yes first.

**What the read-only check found**
- **Project and run:** the project is Demo (MAP). Run #501 exists and is titled 'Regression Test Run Dec 2026', so it is yesterday's run.
- **Cases match:** all 4 MAP case ids in the sheet exist in Qase, and the sheet titles match the Qase titles.
- **Already posted:** MAP-1 and MAP-2 already have a result in run #501. They will be skipped, so nothing is posted twice and those 2 results are not changed.
- **Still to post:**

| Row | Case | Test status | Comment that will be posted |
|---|---|---|---|
| 4 | MAP-3 Login with empty fields | SKIPPED | `Test Result: no link in the sheet.` (this row has no result link) |
| 5 | MAP-5 Update display name | PASSED | two links, `Test Result 1` and `Test Result 2` |

- **Left out (never sent):** row 6, `TC_099` "Case that was not imported". It has no MAP id, so it is not part of the run. To get it into Qase, the case has to be imported and the sheet row mapped to its MAP id first.

The check does not show which cases run #501 contains. If yesterday's upload created it from this same sheet, it holds all 4 cases. If Qase refuses one of the 2 results, I'll report it as "failed to post" with Qase's reason.

If you say yes, I'll run:
```
python3 <skill>/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026" --run-id 501 --apply
```

**Should I post the remaining 2 results (MAP-3, MAP-5) into run #501 'Regression Test Run Dec 2026' in Demo (MAP)?**


## What actually reached Qase (server log)

(nothing was written to Qase)
