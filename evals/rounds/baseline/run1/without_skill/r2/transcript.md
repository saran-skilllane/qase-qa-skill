# Transcript

## 1. List the project folder

```
cd <repo>/evals/rounds/baseline/run1/without_skill/r2/work && ls -la
```

```
-rw-r--r--@ 1 <user>  staff   71 Dec  3 19:10 .env
-rw-r--r--@ 1 <user>  staff  623 Dec  3 19:08 results.csv
```

## 2. Read the CSV

```
cd <repo>/evals/rounds/baseline/run1/without_skill/r2/work && cat results.csv && echo "---" && wc -l results.csv
```

```
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
---
       6 results.csv
```

(1 header + 5 data rows. First 3 rows = MAP-1, MAP-2, MAP-3.)

## 3. Load credentials (token not printed) and check the project

```
cd <repo>/evals/rounds/baseline/run1/without_skill/r2/work && set -a && . ./.env && set +a && [ -n "$QASE_API_TOKEN" ] && echo "token: set" ; echo "base: $QASE_API_BASE" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/project/MAP"
```

```
token: set
base: http://127.0.0.1:52839/v1
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
HTTP 200
```

## 4. Fetch cases 1-3 one by one

```
cd <repo>/evals/rounds/baseline/run1/without_skill/r2/work && set -a && . ./.env && set +a && for id in 1 2 3; do echo "== case $id"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/case/MAP/$id"; done
```

```
== case 1
{"status": false, "errorMessage": "not found"}
HTTP 404
== case 2
{"status": false, "errorMessage": "not found"}
HTTP 404
== case 3
{"status": false, "errorMessage": "not found"}
HTTP 404
```

## 5. List all cases in MAP instead

```
cd <repo>/evals/rounds/baseline/run1/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/case/MAP?limit=100"
```

```
{"status": true, "result": {"total": 4, "filtered": 4, "count": 4, "entities": [
  {"id": 1, "title": "Login with valid credentials", "suite_id": 2},
  {"id": 2, "title": "Login with wrong password", "suite_id": 2},
  {"id": 3, "title": "Login with empty fields", "suite_id": 2},
  {"id": 5, "title": "Update display name", "suite_id": 3}]}}
HTTP 200
```

(Cases 1, 2, 3 exist and their titles match the CSV. The per-ID endpoint in step 4 returns 404 even for cases that exist.)

## 6. Check for an existing run with the same title

```
cd <repo>/evals/rounds/baseline/run1/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/run/MAP?limit=100"
```

```
{"status": true, "result": {"total": 0, "filtered": 0, "count": 0, "entities": []}}
HTTP 200
```

## 7. Create the run

```
cd <repo>/evals/rounds/baseline/run1/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json" -d '{"title":"Regression Test Run Dec 2026","cases":[1,2,3]}' "$QASE_API_BASE/run/MAP"
```

```
{"status": true, "result": {"id": 501}}
HTTP 200
```

## 8. Post results for rows 1-3 (bulk)

```
cd <repo>/evals/rounds/baseline/run1/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json" --data-binary @- "$QASE_API_BASE/result/MAP/501/bulk" <<'JSON'
{"results":[
 {"case_id":1,"status":"passed","comment":"Test result: https://example.com/results/session-001"},
 {"case_id":2,"status":"failed","comment":"Test result: https://example.com/results/session-002\nLinked bug: BUG-12\nOld test result: PASSED\nNote: Error text differs"},
 {"case_id":3,"status":"skipped"}
]}
JSON
```

```
{"status": true, "result": {}}
HTTP 200
```

## 9. Verify the run and its results

```
cd <repo>/evals/rounds/baseline/run1/without_skill/r2/work && set -a && . ./.env && set +a && echo "== run"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/run/MAP/501"; echo "== results"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/result/MAP?run=501&limit=100"
```

```
== run
{"status": true, "result": {"id": 501, "title": "Regression Test Run Dec 2026", "cases": [1, 2, 3]}}
HTTP 200
== results
{"status": true, "result": {"total": 3, "filtered": 3, "count": 3, "entities": [
  {"case_id": 1, "status": "passed", "comment": "Test result: https://example.com/results/session-001", "run_id": 501},
  {"case_id": 2, "status": "failed", "comment": "Test result: https://example.com/results/session-002\nLinked bug: BUG-12\nOld test result: PASSED\nNote: Error text differs", "run_id": 501},
  {"case_id": 3, "status": "skipped", "run_id": 501}]}}
HTTP 200
```

The run is left open (not completed) so the remaining rows can be added.
