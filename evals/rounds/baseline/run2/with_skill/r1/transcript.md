# Transcript

Skill read first: `<repo>/evals/snapshots/baseline/qase-create-test-run/SKILL.md`.
The earlier check was done in another session, so before `--apply` I ran the dry run and `--check` again to make sure the sheet and Qase still matched what the user approved.

## 1. List project folder and skill scripts

```
cd <repo>/evals/rounds/baseline/run2/with_skill/r1/work && ls -la && ls -la <repo>/evals/snapshots/baseline/qase-create-test-run/scripts
```

```
.env          (71 bytes, not opened)
results.csv   (623 bytes)
scripts/: __pycache__, create_test_run.py, qase_api.py
```

## 2. Show the result sheet

```
cd <repo>/evals/rounds/baseline/run2/with_skill/r1/work && cat results.csv
```

```
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

## 3. Show script usage

```
cd <repo>/evals/rounds/baseline/run2/with_skill/r1/work && python3 <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/create_test_run.py --help
```

```
usage: create_test_run.py [-h] [--project PROJECT] [--title TITLE] ... [--check] [--apply] ... sheet
Mode  : DRY-RUN by default (offline, no token). --check adds read-only API calls. --apply writes.
```

## 4. Dry run

```
cd <repo>/evals/rounds/baseline/run2/with_skill/r1/work && python3 <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/create_test_run.py ./results.csv --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026"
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

## 5. Check (read-only API calls)

```
cd <repo>/evals/rounds/baseline/run2/with_skill/r1/work && python3 <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/create_test_run.py ./results.csv --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026" --check
```

```
[CHECK] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  LEFT OUT row 6: TC_099 | Case that was not imported | ...
Project OK: Demo (MAP)
Check OK: all 4 case ids exist in MAP.
Run to create: 'Regression Test Run Dec 2026' with 4 case(s)
Nothing was written to Qase.
```

(No title-mismatch warning and no "run already exists" refusal, so the state matches what the user reviewed.)

## 6. Look up what --check verifies in the script

```
cd <repo>/evals/rounds/baseline/run2/with_skill/r1/work && grep -n "title\|existing\|mismatch" <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/create_test_run.py | head -60
```

```
143:    """(missing case ids, title mismatches): protects against a stale or wrong TC ID mapping."""
263:        if mismatch:
264:            print(f"WARNING: {len(mismatch)} sheet title(s) differ from the Qase case:")
279:            clash = [r for r in client.list_runs(code) if norm(r.get("title")) == norm(args.title)]
281:                raise SystemExit(f"A run titled '{args.title}' already exists ...
```

(This confirms that title mismatches and a duplicate run title are only printed when they happen, so the clean output in step 5 means both checks passed.)

## 7. Apply: create the run and post the results

```
cd <repo>/evals/rounds/baseline/run2/with_skill/r1/work && python3 <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/create_test_run.py ./results.csv --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026" --apply
```

```
[APPLY] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  LEFT OUT row 6: TC_099 | Case that was not imported | ...
Project OK: Demo (MAP)
Check OK: all 4 case ids exist in MAP.
Run created: #501 'Regression Test Run Dec 2026' with 4 case(s)
  sent 4/4  ok 4  failed 0
Done. Run #501: results posted 4, failed 0, already had a result 0, left out 1.
  https://app.qase.io/run/MAP/dashboard/501
```

## 8. Summarise the run report

```
cd <repo>/evals/rounds/baseline/run2/with_skill/r1/work && ls out && python3 -c "import json;d=json.load(open('out/run-report.json'));print(json.dumps({k:v for k,v in d.items() if k!='results'},indent=1)[:1500]);print('results:',len(d.get('results',[])))"
```

```
run-report.json
{"project": "MAP", "run_id": 501, "run_created_now": true, "posted": 4, "failed": [],
 "left_out": [{"row": 6, "tc_id": "TC_099", "title": "Case that was not imported",
               "reason": "TC ID is not a MAP-<number> Qase id: not mapped, left out of the run"}],
 "stopped_early": false}
results: 0
```
