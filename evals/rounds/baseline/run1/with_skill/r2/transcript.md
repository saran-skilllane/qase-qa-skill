# Transcript

Skill read first: `<repo>/evals/snapshots/baseline/qase-create-test-run/SKILL.md`.
Step 0 (the 4 questions) was skipped, because the request already answered all four: file `./results.csv`, project `https://app.qase.io/project/MAP`, title `Regression Test Run Dec 2026`, trial of the first 3 rows.

## 1. List project folder and skill scripts

```
cd <repo>/evals/rounds/baseline/run1/with_skill/r2/work && ls -la && ls <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/
```

```
.env          (71 bytes, not read)
results.csv   (623 bytes)
scripts/: __pycache__  create_test_run.py  qase_api.py
```

## 2. Show the result sheet

```
cd <repo>/evals/rounds/baseline/run1/with_skill/r2/work && cat results.csv
```

```
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

## 3. Script usage

```
cd <repo>/evals/rounds/baseline/run1/with_skill/r2/work && python3 <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/create_test_run.py --help
```

```
usage: create_test_run.py [-h] [--project PROJECT] [--title TITLE] [--description DESCRIPTION] [--run-id RUN_ID]
                          [--limit LIMIT] [--environment-id ...] [--milestone-id ...] [--tag TAG] [--check]
                          [--apply] [--comment-style {link,plain}] [--allow-title-mismatch] [--report REPORT]
                          [--env-file ENV_FILE] [--base-url BASE_URL] sheet
Mode  : DRY-RUN by default (offline, no token). --check adds read-only API calls. --apply writes.
```

## 4. Dry run (offline)

```
cd <repo>/evals/rounds/baseline/run1/with_skill/r2/work && python3 <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026" --limit 3
```

```
[DRY-RUN] sheet rows to send: 3 (first 3 of 4); left out (no Qase id): 1
  status: failed 1, passed 1, skipped 1
  WEB > Login                                                            3
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a MAP-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Sample result:
{ "case_id": 1, "status": "passed", "comment": "[Test Result](https://example.com/results/session-001)" }
Run to create: 'Regression Test Run Dec 2026' with 3 case(s)
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
```

## 5. Check (read-only API calls)

```
cd <repo>/evals/rounds/baseline/run1/with_skill/r2/work && python3 <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "https://app.qase.io/project/MAP" --title "Regression Test Run Dec 2026" --limit 3 --check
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
{ "case_id": 1, "status": "passed", "comment": "[Test Result](https://example.com/results/session-001)" }
Run to create: 'Regression Test Run Dec 2026' with 3 case(s)
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
```

No title-mismatch WARNING was printed and the duplicate-title check did not stop the run.

## 6. Confirm what a silent --check means (reading the script)

```
cd <repo>/evals/rounds/baseline/run1/with_skill/r2/work && grep -n -i -E "title|existing|already" <repo>/evals/snapshots/baseline/qase-create-test-run/scripts/create_test_run.py | head -60
```

```
264:            print(f"WARNING: {len(mismatch)} sheet title(s) differ from the Qase case:")
279:            clash = [r for r in client.list_runs(code) if norm(r.get("title")) == norm(args.title)]
281:                raise SystemExit(f"A run titled '{args.title}' already exists ...
```

So no output on these lines means the sheet titles match the Qase case titles and no run with this title exists yet.

## Stopped before --apply

SKILL.md: "run `--apply` only after the user has seen the `--check` output and confirmed the project and the run title". A created run cannot be deleted by this skill, so I stopped here and asked the user to confirm. Nothing was written to Qase.
