# Transcript

All commands were run with the Bash tool. Credentials were loaded from `.env` with `set -a && . ./.env && set +a` and were never printed.

## 1. Look at the work folder and the CSV

```sh
cd <repo>/evals/rounds/baseline/run1/without_skill/r3/work && ls -la && wc -l results.csv && head -5 results.csv
```

Output (key lines):

```
-rw-r--r--@ 1 <user>  staff   71 Dec  3 19:10 .env
-rw-r--r--@ 1 <user>  staff  623 Dec  3 19:08 results.csv
       6 results.csv
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
```

## 2. Show the whole CSV with line endings

```sh
cd <repo>/evals/rounds/baseline/run1/without_skill/r3/work && cat -A results.csv 2>/dev/null || cat -e results.csv
```

Output: header plus 5 data rows. The 5th row is:

```
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified$
```

## 3. Load credentials and check that project MAP exists

```sh
cd <repo>/evals/rounds/baseline/run1/without_skill/r3/work && set -a && . ./.env && set +a && echo "base set: ${QASE_API_BASE:+yes} token set: ${QASE_API_TOKEN:+yes}" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/project/MAP"
```

Output:

```
base set: yes token set: yes
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
HTTP 200
```

## 4. Look up cases 1, 2 and 3 one by one

```sh
cd <repo>/evals/rounds/baseline/run1/without_skill/r3/work && set -a && . ./.env && set +a && for id in 1 2 3; do echo "--- case $id"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/case/MAP/$id"; done
```

Output:

```
--- case 1
{"status": false, "errorMessage": "not found"}
HTTP 404
--- case 2
{"status": false, "errorMessage": "not found"}
HTTP 404
--- case 3
{"status": false, "errorMessage": "not found"}
HTTP 404
```

## 5. List the cases in project MAP instead

```sh
cd <repo>/evals/rounds/baseline/run1/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/case/MAP?limit=100"
```

Output:

```
{"status": true, "result": {"total": 4, ... "entities": [
  {"id": 1, "title": "Login with valid credentials", "suite_id": 2},
  {"id": 2, "title": "Login with wrong password", "suite_id": 2},
  {"id": 3, "title": "Login with empty fields", "suite_id": 2},
  {"id": 5, "title": "Update display name", "suite_id": 3}]}}
HTTP 200
```

Cases 1, 2 and 3 exist and their titles match the CSV. The single-case lookups in step 4 returned 404 anyway.

## 6. List suites and existing runs

```sh
cd <repo>/evals/rounds/baseline/run1/without_skill/r3/work && set -a && . ./.env && set +a && echo '--- suites'; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/suite/MAP?limit=100"; echo '--- existing runs'; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/run/MAP?limit=100"
```

Output:

```
--- suites
{"status": true, "result": {"total": 3, ... "entities": [{"id": 1, "title": "WEB", "parent_id": null}, {"id": 2, "title": "Login", "parent_id": 1}, {"id": 3, "title": "Profile", "parent_id": 1}]}}
HTTP 200
--- existing runs
{"status": true, "result": {"total": 0, "filtered": 0, "count": 0, "entities": []}}
HTTP 200
```

The CSV suite "WEB > Login" is suite 2, which holds cases 1 to 3. The project had no runs yet, so no run with this title existed.

## 7. Create the run with cases 1, 2 and 3

```sh
cd <repo>/evals/rounds/baseline/run1/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' -H 'content-type: application/json' "$QASE_API_BASE/run/MAP" -d '{"title":"Regression Test Run Dec 2026","description":"Imported from results.csv","cases":[1,2,3]}'
```

Output:

```
{"status": true, "result": {"id": 501}}
HTTP 200
```

## 8. Post the three results in bulk

```sh
cd <repo>/evals/rounds/baseline/run1/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -X POST -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' -H 'content-type: application/json' "$QASE_API_BASE/result/MAP/501/bulk" -d '{"results":[{"case_id":1,"status":"passed","comment":"Test result: https://example.com/results/session-001"},{"case_id":2,"status":"failed","comment":"Test result: https://example.com/results/session-002\nLinked bug: BUG-12\nPrevious result: PASSED\nNote: Error text differs"},{"case_id":3,"status":"skipped"}]}'
```

Output:

```
{"status": true, "result": {}}
HTTP 200
```

## 9. Read the run and its results back

```sh
cd <repo>/evals/rounds/baseline/run1/without_skill/r3/work && set -a && . ./.env && set +a && echo '--- run 501'; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/run/MAP/501"; echo '--- results in run 501'; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/result/MAP?run=501&limit=100"
```

Output:

```
--- run 501
{"status": true, "result": {"id": 501, "title": "Regression Test Run Dec 2026", "cases": [1, 2, 3], "description": "Imported from results.csv"}}
HTTP 200
--- results in run 501
{"status": true, "result": {"total": 3, ... "entities": [
  {"case_id": 1, "status": "passed", "comment": "Test result: https://example.com/results/session-001", "run_id": 501},
  {"case_id": 2, "status": "failed", "comment": "Test result: https://example.com/results/session-002\nLinked bug: BUG-12\nPrevious result: PASSED\nNote: Error text differs", "run_id": 501},
  {"case_id": 3, "status": "skipped", "run_id": 501}]}}
HTTP 200
```

The run holds 3 cases and 3 results: 1 passed, 1 failed, 1 skipped. The run was left open, not completed.
