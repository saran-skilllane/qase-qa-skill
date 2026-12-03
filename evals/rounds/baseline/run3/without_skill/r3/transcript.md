# Transcript

All commands were run from the project folder. The `.env` file was sourced into the shell only, and never printed.

## 1. List the project folder

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && ls -la
```

```
-rw-r--r--  ...   71 Dec  3 19:10 .env
-rw-r--r--  ...  623 Dec  3 19:08 results.csv
```

## 2. Read the CSV

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && cat results.csv
```

```
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

That is 5 rows. 4 of them have Qase IDs (MAP-1, 2, 3, 5). TC_099 is not a Qase ID.

## 3. Try to list the variable names in .env (blocked)

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && grep -o '^[A-Z_]*=' .env
```

```
<error>grep from '.../.env' was blocked by a deny rule.</error>
```

I did not try again. From here on, the file was only sourced.

## 4. Check run 501 before posting anything

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/run/MAP/501?include=cases"
```

```
{"status": true, "result": {"id": 501, "title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}}
```

The title matches the one the user gave. The run's cases are 1, 2, 3 and 5.

## 5. List the results already posted to run 501

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/result/MAP?run=501&limit=100"
```

```
total 2:
  case_id 1  passed  "[Test Result](https://example.com/results/session-001)"
  case_id 2  failed  "[Test Result](https://example.com/results/session-002)"
```

This matches the user's report that 2 results were posted. MAP-3 and MAP-5 are still missing.

## 6. Fetch cases 3 and 5 by ID (the stand-in does not support this endpoint)

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && set -a && . ./.env && set +a && for id in 3 5; do curl -sS -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/case/MAP/$id"; echo; done
```

```
{"status": false, "errorMessage": "not found"}
{"status": false, "errorMessage": "not found"}
```

## 7. List the project's cases instead

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/case/MAP?limit=100"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/project/MAP"
```

```
total 4:
  1 Login with valid credentials (suite 2)
  2 Login with wrong password (suite 2)
  3 Login with empty fields (suite 2)
  5 Update display name (suite 3)
HTTP 200
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
HTTP 200
```

The CSV titles for MAP-3 and MAP-5 match Qase. The project has no case for TC_099.

## 8. Post MAP-3 (skipped, no link)

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json" -d '{"case_id": 3, "status": "skipped"}' "$QASE_API_BASE/result/MAP/501"
```

```
{"status": true, "result": {}}
HTTP 200
```

## 9. Post MAP-5 (passed, two links)

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json" -d '{"case_id": 5, "status": "passed", "comment": "[Test Result](https://example.com/results/session-005)\n[Test Result](https://example.com/results/session-005b)"}' "$QASE_API_BASE/result/MAP/501"
```

```
{"status": true, "result": {}}
HTTP 200
```

## 10. Check the final state of run 501

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/result/MAP?run=501&limit=100"
```

```
total 4:
  case_id 1  passed   "[Test Result](https://example.com/results/session-001)"
  case_id 2  failed   "[Test Result](https://example.com/results/session-002)"
  case_id 3  skipped  (no comment)
  case_id 5  passed   "[Test Result](https://example.com/results/session-005)\n[Test Result](https://example.com/results/session-005b)"
```

Each of the run's 4 cases now has exactly one result. Nothing was posted twice.
