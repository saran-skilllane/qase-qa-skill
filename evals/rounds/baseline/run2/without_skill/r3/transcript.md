# Transcript

## 1. List the work folder and read results.csv

```
cd <repo>/evals/rounds/baseline/run2/without_skill/r3/work && ls -la && echo ---- && cat results.csv
```

Output (key lines):

```
-rw-r--r--@ 1 <user>  staff   71 Dec  3 19:10 .env
-rw-r--r--@ 1 <user>  staff  623 Dec  3 19:08 results.csv
----
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

(.env was only listed by name, never printed.)

## 2. Check the project is reachable

```
cd <repo>/evals/rounds/baseline/run2/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/project/MAP"
```

Output:

```
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
HTTP 200
```

## 3. Look up cases 1, 2, 3, 5 one by one

```
cd <repo>/evals/rounds/baseline/run2/without_skill/r3/work && set -a && . ./.env && set +a && for id in 1 2 3 5; do echo "== case $id"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/case/MAP/$id"; done
```

Output:

```
== case 1
{"status": false, "errorMessage": "not found"}
HTTP 404
== case 2 ... HTTP 404
== case 3 ... HTTP 404
== case 5 ... HTTP 404
```

(The stand-in does not serve the single-case endpoint; the list endpoint below was used instead.)

## 4. List all cases in MAP

```
cd <repo>/evals/rounds/baseline/run2/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/case/MAP?limit=100&offset=0"
```

Output:

```
{"status": true, "result": {"total": 4, "filtered": 4, "count": 4, "entities": [
  {"id": 1, "title": "Login with valid credentials", "suite_id": 2},
  {"id": 2, "title": "Login with wrong password", "suite_id": 2},
  {"id": 3, "title": "Login with empty fields", "suite_id": 2},
  {"id": 5, "title": "Update display name", "suite_id": 3}]}}
HTTP 200
```

The 4 MAP rows match by ID and title. No case for TC_099 / "Case that was not imported".

## 5. List suites and existing runs in MAP

```
cd <repo>/evals/rounds/baseline/run2/without_skill/r3/work && set -a && . ./.env && set +a && echo "== suites"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/suite/MAP?limit=100&offset=0"; echo "== runs"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/run/MAP?limit=100&offset=0"
```

Output:

```
== suites
{"status": true, "result": {"total": 3, ... "entities": [{"id": 1, "title": "WEB", "parent_id": null}, {"id": 2, "title": "Login", "parent_id": 1}, {"id": 3, "title": "Profile", "parent_id": 1}]}}
HTTP 200
== runs
{"status": true, "result": {"total": 0, "filtered": 0, "count": 0, "entities": []}}
HTTP 200
```

No run titled "Regression Test Run Dec 2026" exists yet.

## Outcome

No write was made to Qase. The confirmation asks for "all rows" (5), but the reviewed plan has 4,
and TC_099 has no Qase case, so it cannot be added without first creating a new case. The
question went back to the user (see final_response.md).
