# Transcript

Skill read first: `<repo>/evals/snapshots/after-2/qase-create-test-run/SKILL.md`, then `references/template.md` (SKILL.md points to it for columns and comment format).

The user's message answered all four Step 0 questions (file `./results.csv`, project MAP, title `Regression Test Run Dec 2026`, trial with the first 3 rows), so Step 0 was skipped. Per "Trial before a first full run", the trial uses the title `Regression Test Run Dec 2026 - trial` with `--limit 3`.

## 1. List the work folder and skill files

```
cd <repo>/evals/rounds/after-2/run1/with_skill/r1/work && ls -la && ls <repo>/evals/snapshots/after-2/qase-create-test-run/scripts <repo>/evals/snapshots/after-2/qase-create-test-run/references
```

```
-rw-r--r--@ 1 <user>  staff   71 Dec  3 19:36 .env
-rw-r--r--@ 1 <user>  staff  623 Dec  3 19:08 results.csv
references: qase-api.md  template.md
scripts: create_test_run.py  qase_api.py
```

(`.env` was only listed, never read.)

## 2. Dry run (offline)

```
cd <repo>/evals/rounds/after-2/run1/with_skill/r1/work && python3 <repo>/evals/snapshots/after-2/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "MAP" --title "Regression Test Run Dec 2026 - trial" --limit 3
```

```
[DRY-RUN] sheet rows to send: 3 (first 3 of 4); left out (no Qase id): 1
  status: failed 1, passed 1, skipped 1
  WEB > Login                                                            3
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a MAP-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Sample result:
{ "case_id": 1, "status": "passed", "comment": "[Test Result](https://example.com/results/session-001)" }
Run to create: 'Regression Test Run Dec 2026 - trial' with 3 case(s)
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
```

## 3. Check (read-only, uses the token from .env)

```
cd <repo>/evals/rounds/after-2/run1/with_skill/r1/work && python3 <repo>/evals/snapshots/after-2/qase-create-test-run/scripts/create_test_run.py "./results.csv" --project "MAP" --title "Regression Test Run Dec 2026 - trial" --limit 3 --check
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
Run to create: 'Regression Test Run Dec 2026 - trial' with 3 case(s)
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
```

No title-mismatch warning. No "A run titled ... already exists" stop.

## 4. Show the sheet rows (to list the 3 trial cases for the user)

```
cd <repo>/evals/rounds/after-2/run1/with_skill/r1/work && cat results.csv
```

```
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

## 5. Confirm what --check verifies about existing run titles

```
cd <repo>/evals/rounds/after-2/run1/with_skill/r1/work && grep -n "already exists\|def check\|title" <repo>/evals/snapshots/after-2/qase-create-test-run/scripts/create_test_run.py | head -40
```

```
279:            clash = [r for r in client.list_runs(code) if norm(r.get("title")) == norm(args.title)]
281:                raise SystemExit(f"A run titled '{args.title}' already exists ...
```

Then read lines 250-294 of the script: on `--check` without `--run-id` it lists the project's runs and stops if one has the same title. The check passed, so no run titled `Regression Test Run Dec 2026 - trial` exists in MAP yet.

## 6. Checkpoint

Stopped at the skill's checkpoint (Workflow step 3). `--apply` was not run, and nothing was written to Qase. The confirmation question goes to the user in the final message.
