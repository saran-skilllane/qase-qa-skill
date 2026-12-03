# Transcript

Skill read first: `<repo>/evals/snapshots/after-1/qase-create-test-run/SKILL.md`
(section "Continue a stopped run": run `--check --run-id <id>` first; rule "Never run `--apply` before the user has seen the `--check` output and said yes").

## 1. List work folder and skill scripts

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r3/work && ls -la && ls <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/
```

```
.env          (71 bytes, not opened)
results.csv   (623 bytes)
create_test_run.py
qase_api.py
```

## 2. Script usage

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r3/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py --help
```

```
--run-id RUN_ID  post results into this existing run instead of creating one (cases that already have a result in it are skipped)
--check          dry-run plus read-only API calls
--apply          create the run and post the results
Example: python create_test_run.py results.csv --project MAP --run-id 12 --apply   # resume a run
```

## 3. Show the result sheet

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r3/work && cat results.csv
```

```
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

## 4. Dry run (offline) into run 501

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r3/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --run-id 501
```

```
[DRY-RUN] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  WEB > Login     3
  WEB > Profile   1
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a MAP-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Sample result: {"case_id": 1, "status": "passed", "comment": "[Test Result](https://example.com/results/session-001)"}
Nothing was written to Qase.
```

## 5. Read-only check against run 501

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r3/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --run-id 501 --check
```

```
[CHECK] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a MAP-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Project OK: Demo (MAP)
Check OK: all 4 case ids exist in MAP.
Existing run: #501 'Regression Test Run Dec 2026'
  2 case(s) already have a result in this run and will be skipped
Sample result: {"case_id": 3, "status": "skipped", "comment": "Test Result: no link in the sheet."}
Nothing was written to Qase.
```

No title-mismatch warning.

## 6. Comment format reference (SKILL.md points here)

Read `<repo>/evals/snapshots/after-1/qase-create-test-run/references/template.md`:
a cell with several URLs becomes `Test Result 1`, `Test Result 2`, so MAP-5's two links are both kept; an empty cell becomes `Test Result: no link in the sheet.`

## Stopped at the checkpoint

`--apply` was NOT run. The skill says never to apply before the user has seen the `--check` output and said yes. Nothing was written to Qase.
