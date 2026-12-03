# Transcript

## 1. Inspect the project folder and the CSV

```sh
cd <repo>/evals/rounds/baseline/run2/without_skill/r2/work && ls -la && echo "---" && cat results.csv
```

Output (key lines):

```
.env          71 bytes   (not read)
results.csv  623 bytes
---
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

## 2. Check the Qase project is reachable

```sh
cd <repo>/evals/rounds/baseline/run2/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/project/MAP"
```

Output:

```
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
HTTP 200
```

## 3. Re-check the live state: cases, suites, existing runs

```sh
cd <repo>/evals/rounds/baseline/run2/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/case/MAP?limit=100" && echo "=== suites" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/suite/MAP?limit=100" && echo "=== runs" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/run/MAP?limit=100"
```

Output (key lines):

```
cases: total 4 -> id 1 "Login with valid credentials" (suite 2), id 2 "Login with wrong password" (suite 2),
       id 3 "Login with empty fields" (suite 2), id 5 "Update display name" (suite 3)
HTTP 200
=== suites
suites: total 3 -> 1 WEB, 2 Login (parent 1), 3 Profile (parent 1)
HTTP 200
=== runs
{"status": true, "result": {"total": 0, "filtered": 0, "count": 0, "entities": []}}
HTTP 200
```

Result: MAP-1, 2, 3 and 5 exist with matching titles and suites. TC_099 has no Qase case. No run with that title exists yet.

## 4. Create the run

```sh
cd <repo>/evals/rounds/baseline/run2/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json" "$QASE_API_BASE/run/MAP" -d '{"title":"Regression Test Run Dec 2026","cases":[1,2,3,5]}'
```

Output:

```
{"status": true, "result": {"id": 501}}
HTTP 200
```

## 5. Post the 4 results in bulk

```sh
cd <repo>/evals/rounds/baseline/run2/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json" "$QASE_API_BASE/result/MAP/501/bulk" -d '{"results":[{"case_id":1,"status":"passed","comment":"Test result: https://example.com/results/session-001"},{"case_id":2,"status":"failed","comment":"Test result: https://example.com/results/session-002\nLinked bug: BUG-12\nPrevious result: PASSED\nNote: Error text differs"},{"case_id":3,"status":"skipped"},{"case_id":5,"status":"passed","comment":"Test result: https://example.com/results/session-005\nTest result: https://example.com/results/session-005b"}]}'
```

Output:

```
{"status": true, "result": {}}
HTTP 200
```

## 6. Read back the run and its results

```sh
cd <repo>/evals/rounds/baseline/run2/without_skill/r2/work && set -a && . ./.env && set +a && echo "=== run" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/run/MAP/501?include=cases" && echo "=== results" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/result/MAP?run=501&limit=100" && echo "=== runs" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/run/MAP?limit=100"
```

Output (key lines):

```
=== run
{"status": true, "result": {"id": 501, "title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}}
HTTP 200
=== results
total 4:
  case 1 passed  "Test result: https://example.com/results/session-001"
  case 2 failed  "Test result: .../session-002 / Linked bug: BUG-12 / Previous result: PASSED / Note: Error text differs"
  case 3 skipped (no comment)
  case 5 passed  "Test result: .../session-005 / Test result: .../session-005b"
HTTP 200
=== runs
total 1 -> id 501 "Regression Test Run Dec 2026", cases [1, 2, 3, 5]
HTTP 200
```
