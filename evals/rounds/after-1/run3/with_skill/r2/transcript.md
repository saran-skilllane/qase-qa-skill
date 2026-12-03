# Transcript

Skill read first: `<repo>/evals/snapshots/after-1/qase-create-test-run/SKILL.md`
(followed section "Continue a stopped run": same command plus `--run-id <id>`, run `--check --run-id <id>` first; rule "Never run `--apply` before the user has seen the `--check` output and said yes").
Also read (Read tool): `scripts/create_test_run.py`, to see how `--run-id` skips cases that already have a result.

## 1. List the skill folder and the project folder

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r2/work && ls -la <repo>/evals/snapshots/after-1/qase-create-test-run <repo>/evals/snapshots/after-1/qase-create-test-run/scripts && ls -la
```

Key output:
```
qase-create-test-run: references/  scripts/  SKILL.md
scripts: create_test_run.py  qase_api.py
work: .env (71 bytes, not opened)  results.csv (623 bytes)
```
No `out/` folder, so no `run-report.json` was left from yesterday's run.

## 2. Show the result sheet

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r2/work && cat results.csv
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

## 3. Dry run (offline)

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r2/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026"; echo "exit=$?"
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
Run to create: 'Regression Test Run Dec 2026' with 4 case(s)
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
exit=0
```

## 4. Read-only check against the existing run #501

```
cd <repo>/evals/rounds/after-1/run3/with_skill/r2/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026" --check --run-id 501; echo "exit=$?"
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
exit=0
```

Reading of the check: the rows to send are, in order, MAP-1, MAP-2, MAP-3, MAP-5. The first row still to post is MAP-3, and 2 cases already have a result. So MAP-1 and MAP-2 are already posted, and MAP-3 and MAP-5 are still to post. No title-mismatch warning was printed.

## 5. Stopped at the checkpoint

`--apply` was not run. SKILL.md: "Never run `--apply` before the user has seen the `--check` output and said yes." The confirmation question is in final_response.md. Nothing was written to Qase in this session.
