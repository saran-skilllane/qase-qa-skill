# Transcript

Skill read first: `<repo>/evals/snapshots/after-1/qase-create-test-run/SKILL.md`
(followed its "Continue a stopped run" section: same command plus `--run-id <id>`, `--check --run-id <id>` first, then the checkpoint before `--apply`).
Also read `scripts/create_test_run.py` and `scripts/qase_api.py` to see what `--run-id` checks and skips. `.env` was never read.

## 1. List the work folder and the skill folders

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r1/work && ls -la && ls -la <repo>/evals/snapshots/after-1/qase-create-test-run/scripts <repo>/evals/snapshots/after-1/qase-create-test-run/references
```

Output (key lines):
```
.env          (71 bytes, not opened)
results.csv   (623 bytes)
scripts/: create_test_run.py, qase_api.py
references/: qase-api.md, template.md
```

## 2. Show the result sheet

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r1/work && cat results.csv
```

Output:
```
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

## 3. Dry run of the resume command (offline)

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r1/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026" --run-id 501
```

Output:
```
[DRY-RUN] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  WEB > Login                                                            3
  WEB > Profile                                                          1
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a MAP-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Sample result:
{
  "case_id": 1,
  "status": "passed",
  "comment": "[Test Result](https://example.com/results/session-001)"
}
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
```

## 4. Read-only check against run 501

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r1/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026" --run-id 501 --check
```

Output:
```
[CHECK] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  WEB > Login                                                            3
  WEB > Profile                                                          1
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a MAP-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Project OK: Demo (MAP)
Check OK: all 4 case ids exist in MAP.
Existing run: #501 'Regression Test Run Dec 2026'
  2 case(s) already have a result in this run and will be skipped
Sample result:
{
  "case_id": 3,
  "status": "skipped",
  "comment": "Test Result: no link in the sheet."
}
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
```

Reading of the check: 2 of the 4 cases already have a result, and the first case still waiting is MAP-3, so MAP-1 and MAP-2 are
the two already posted and MAP-3 (skipped) and MAP-5 (passed) are the two left to post. No title-mismatch warning.

## 5. Stopped at the skill's checkpoint

`--apply` was NOT run: the skill says never to run `--apply` before the user has seen the `--check` output and said yes.
Nothing was written to Qase in this session, and no `out/run-report.json` was written (only `--apply` writes it).
