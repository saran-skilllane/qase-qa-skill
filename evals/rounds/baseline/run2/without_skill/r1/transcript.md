# Transcript

## 1. Read the CSV

```
cd <repo>/evals/rounds/baseline/run2/without_skill/r1/work && ls -la && echo "---" && cat results.csv
```

Output (key lines):

```
.env          71 bytes   (not read)
results.csv  623 bytes   modified Dec 3 19:08
---
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

## 2. Check the project (read-only)

```
cd <repo>/evals/rounds/baseline/run2/without_skill/r1/work && set -a && . ./.env && set +a && echo "base host: $(echo "$QASE_API_BASE" | sed -E 's#(https?://[^/]+).*#\1#')" && curl -s -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/project/MAP"
```

Output:

```
base host: http://127.0.0.1:52844
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
HTTP 200
```

## 3. Fetch cases one by one (read-only)

```
cd <repo>/evals/rounds/baseline/run2/without_skill/r1/work && set -a && . ./.env && set +a && for id in 1 2 3 5; do echo "== case $id"; curl -s -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/case/MAP/$id"; done
```

Output:

```
== case 1  {"status": false, "errorMessage": "not found"}  HTTP 404
== case 2  {"status": false, "errorMessage": "not found"}  HTTP 404
== case 3  {"status": false, "errorMessage": "not found"}  HTTP 404
== case 5  {"status": false, "errorMessage": "not found"}  HTTP 404
```

(The stand-in does not serve the single-case endpoint; the list endpoint in step 4 was used instead.)

## 4. List cases, suites and runs (read-only)

```
cd <repo>/evals/rounds/baseline/run2/without_skill/r1/work && set -a && . ./.env && set +a && echo "== cases"; curl -s -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/case/MAP?limit=100"; echo "== suites"; curl -s -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/suite/MAP?limit=100"; echo "== runs"; curl -s -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/run/MAP?limit=100"
```

Output:

```
== cases   total 4
  id 1 "Login with valid credentials"  suite_id 2
  id 2 "Login with wrong password"     suite_id 2
  id 3 "Login with empty fields"       suite_id 2
  id 5 "Update display name"           suite_id 3
HTTP 200
== suites  total 3
  id 1 "WEB" (root) · id 2 "Login" (parent 1) · id 3 "Profile" (parent 1)
HTTP 200
== runs    total 0
HTTP 200
```

## Result

- MAP-1, MAP-2, MAP-3 and MAP-5 still match Qase (same IDs, titles and suites).
- TC_099 has no case in Qase. The project only has cases 1, 2, 3 and 5.
- There are no runs in MAP yet, so nothing has been created before.
- No write calls were made. No run was created, because "all rows" (5) does not match the plan that was reviewed (4 in, TC_099 left out), and TC_099 cannot go into a run without first creating a new test case.
