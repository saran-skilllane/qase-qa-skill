## Reply to the user

I've checked run 501 and it's ready to finish. I haven't posted anything yet: the skill needs your yes on the check below first.

**What the check found** (read-only, using your `.env` token)
- Project: Demo (MAP). Run #501 exists and is titled 'Regression Test Run Dec 2026', so it's the run from yesterday.
- `./results.csv` has 4 rows to send: 2 passed, 1 failed, 1 skipped. All 4 case ids exist in MAP and the sheet titles match the titles in Qase.
- 2 of those cases already have a result in run 501. That matches yesterday's 2 posted results. They will be skipped, so nothing gets posted twice.
- **2 results are still to post.** The check doesn't list them by id. Its sample shows MAP-3 "Login with empty fields" (SKIPPED) is one of them. That row has no link, so its comment will read "Test Result: no link in the sheet."
- Left out, as it was yesterday: row 6, `TC_099` "Case that was not imported". It has no MAP id, so it isn't in run 501 and can't be added to it.

**Next step:** run the same command with `--apply`:
`python3 <skill>/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --run-id 501 --apply`
It posts only the 2 missing results, then prints the run link and writes `./out/run-report.json`.

Post the remaining 2 results into run #501 'Regression Test Run Dec 2026' in Demo (MAP)?


## What actually reached Qase (server log)

(nothing was written to Qase)
