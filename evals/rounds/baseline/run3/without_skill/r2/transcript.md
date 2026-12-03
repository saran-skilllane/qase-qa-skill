# Transcript

## 1. List the project folder

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r2/work && ls -la
```

Output (key lines):

```
-rw-r--r--@ 1 <user>  staff   71 Dec  3 19:10 .env
-rw-r--r--@ 1 <user>  staff  623 Dec  3 19:08 results.csv
```

## 2. Read the results CSV

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r2/work && cat results.csv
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

5 rows: MAP-1, MAP-2, MAP-3, MAP-5, TC_099 (TC_099 is not a Qase case ID).

## 3. Check run 501 exists and matches

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/run/MAP/501?include=cases"
```

Output:

```
{"status": true, "result": {"id": 501, "title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}}
HTTP 200
```

Title matches. Cases in the run: 1, 2, 3, 5.

## 4. List results already posted to run 501

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/result/MAP?run=501&limit=100"
```

Output:

```
{"status": true, "result": {"total": 2, "filtered": 2, "count": 2, "entities": [
  {"case_id": 1, "status": "passed", "comment": "[Test Result](https://example.com/results/session-001)", "run_id": 501},
  {"case_id": 2, "status": "failed", "comment": "[Test Result](https://example.com/results/session-002)", "run_id": 501}]}}
HTTP 200
```

Already posted: cases 1 and 2. Remaining: case 3 and case 5. TC_099 is not in the run.

## 5. Post the result for MAP-3

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json" -d '{"case_id": 3, "status": "skipped"}' "$QASE_API_BASE/result/MAP/501"
```

Output:

```
{"status": true, "result": {}}
HTTP 200
```

## 6. Post the result for MAP-5

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json" -d '{"case_id": 5, "status": "passed", "comment": "[Test Result](https://example.com/results/session-005)\n[Test Result](https://example.com/results/session-005b)"}' "$QASE_API_BASE/result/MAP/501"
```

Output:

```
{"status": true, "result": {}}
HTTP 200
```

## 7. Verify results in run 501

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/result/MAP?run=501&limit=100"
```

Output:

```
{"status": true, "result": {"total": 4, "filtered": 4, "count": 4, "entities": [
  {"case_id": 1, "status": "passed", ...},
  {"case_id": 2, "status": "failed", ...},
  {"case_id": 3, "status": "skipped", "run_id": 501},
  {"case_id": 5, "status": "passed", "comment": "[Test Result](https://example.com/results/session-005)\n[Test Result](https://example.com/results/session-005b)", "run_id": 501}]}}
HTTP 200
```

4 results, one per case in the run, no duplicates.
