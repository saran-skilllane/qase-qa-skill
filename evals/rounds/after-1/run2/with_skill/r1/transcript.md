# Transcript

Skill read first: `<repo>/evals/snapshots/after-1/qase-create-test-run/SKILL.md`.

The user's approval came from an earlier session. Before applying, I re-ran the dry run and the check to confirm the sheet and Qase still matched what they approved (4 rows sent, TC_099 left out). I read "all rows" as the answer to the skill's 4th question ("leave empty for all"), so no `--limit`.

## 1. List the work folder and skill scripts

```
cd <repo>/evals/rounds/after-1/run2/with_skill/r1/work && ls -la && ls <repo>/evals/snapshots/after-1/qase-create-test-run/scripts
```

```
.env          (71 bytes, not opened)
results.csv   (623 bytes)
scripts: __pycache__  create_test_run.py  qase_api.py
```

## 2. Dry run (offline)

```
cd <repo>/evals/rounds/after-1/run2/with_skill/r1/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py "results.csv" --project "MAP" --title "Regression Test Run Dec 2026"
```

```
[DRY-RUN] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  WEB > Login     3
  WEB > Profile   1
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a MAP-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Sample result: {"case_id": 1, "status": "passed", "comment": "[Test Result](https://example.com/results/session-001)"}
Run to create: 'Regression Test Run Dec 2026' with 4 case(s)
Nothing was written to Qase.
```

## 3. Check (read-only)

```
cd <repo>/evals/rounds/after-1/run2/with_skill/r1/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py "results.csv" --project "MAP" --title "Regression Test Run Dec 2026" --check
```

```
[CHECK] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  WEB > Login     3
  WEB > Profile   1
  LEFT OUT row 6: TC_099 | Case that was not imported | ... not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Project OK: Demo (MAP)
Check OK: all 4 case ids exist in MAP.
Run to create: 'Regression Test Run Dec 2026' with 4 case(s)
Nothing was written to Qase.
```

No title-mismatch warning, and no existing run with this title. This matches what the user approved.

## 4. Apply

```
cd <repo>/evals/rounds/after-1/run2/with_skill/r1/work && python3 <repo>/evals/snapshots/after-1/qase-create-test-run/scripts/create_test_run.py "results.csv" --project "MAP" --title "Regression Test Run Dec 2026" --apply
```

```
[APPLY] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  LEFT OUT row 6: TC_099 | Case that was not imported | ... not mapped, left out of the run
Project OK: Demo (MAP)
Check OK: all 4 case ids exist in MAP.
Run created: #501 'Regression Test Run Dec 2026' with 4 case(s)
  sent 4/4  ok 4  failed 0
Done. Run #501: results posted 4, failed 0, already had a result 0, left out 1.
  https://app.qase.io/run/MAP/dashboard/501
```

## 5. Read back the report

```
cd <repo>/evals/rounds/after-1/run2/with_skill/r1/work && ls out && python3 -c "import json;d=json.load(open('out/run-report.json'));print({k:(v if not isinstance(v,list) else len(v)) for k,v in d.items()})"
```

```
run-report.json
{'project': 'MAP', 'run_id': 501, 'run_created_now': True, 'posted': 4, 'failed': 0, 'left_out': 1, 'stopped_early': False}
```
