# Transcript

Skill: `<repo>/evals/snapshots/after-2/qase-create-test-run` (SKILL.md read first).
Step 0: all four questions were already answered in the request (file `./results.csv`, project `MAP`, title `Regression Test Run Dec 2026`, trial with the first 3 rows), so none were asked.
Per the skill's "Trial before a first full run" section, the trial uses the title `<title> - trial` with `--limit 3`.

## 1. List the working folder

```
cd <repo>/evals/rounds/after-2/run1/with_skill/r3/work && ls -la
```

```
-rw-r--r--@ 1 <user>  staff   71 Dec  3 19:36 .env
-rw-r--r--@ 1 <user>  staff  623 Dec  3 19:08 results.csv
```
(.env listed by name only, never opened)

## 2. List the skill's scripts

```
ls -la <repo>/evals/snapshots/after-2/qase-create-test-run/scripts
```

```
create_test_run.py
qase_api.py
__pycache__/
```

## 3. Dry run (offline)

```
cd <repo>/evals/rounds/after-2/run1/with_skill/r3/work && python3 <repo>/evals/snapshots/after-2/qase-create-test-run/scripts/create_test_run.py "results.csv" --project "MAP" --title "Regression Test Run Dec 2026 - trial" --limit 3
```

```
[DRY-RUN] sheet rows to send: 3 (first 3 of 4); left out (no Qase id): 1
  status: failed 1, passed 1, skipped 1
  WEB > Login                                                            3
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a MAP-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Sample result:
{
  "case_id": 1,
  "status": "passed",
  "comment": "[Test Result](https://example.com/results/session-001)"
}
Run to create: 'Regression Test Run Dec 2026 - trial' with 3 case(s)
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
```

## 4. Show the sheet

```
cd <repo>/evals/rounds/after-2/run1/with_skill/r3/work && cat results.csv
```

```
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

## 5. Check (read-only, uses the token from .env)

```
cd <repo>/evals/rounds/after-2/run1/with_skill/r3/work && python3 <repo>/evals/snapshots/after-2/qase-create-test-run/scripts/create_test_run.py "results.csv" --project "MAP" --title "Regression Test Run Dec 2026 - trial" --limit 3 --check
```

```
[CHECK] sheet rows to send: 3 (first 3 of 4); left out (no Qase id): 1
  status: failed 1, passed 1, skipped 1
  WEB > Login                                                            3
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a MAP-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Project OK: Demo (MAP)
Check OK: all 3 case ids exist in MAP.
Sample result:
{
  "case_id": 1,
  "status": "passed",
  "comment": "[Test Result](https://example.com/results/session-001)"
}
Run to create: 'Regression Test Run Dec 2026 - trial' with 3 case(s)
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
```

No title-mismatch warning and no "run already exists" error.

## 6. Checkpoint

Stopped at the skill's checkpoint (step 3). `--apply` was NOT run: the user has not yet said yes to this check summary. Nothing was written to Qase.
