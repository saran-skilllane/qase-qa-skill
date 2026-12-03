# Transcript

## 1. List the project folder

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r1/work && ls -la
```

```
-rw-r--r--@ 1 <user>  staff   71 Dec  3 19:10 .env
-rw-r--r--@ 1 <user>  staff  623 Dec  3 19:08 results.csv
```

## 2. Read the results CSV

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r1/work && cat results.csv
```

```
Qase suite,TC ID,Test title,Test Status,Test Result Link,Linked Bug,Old Test Result,Note,Reclassified
WEB > Login,MAP-1,Login with valid credentials,PASSED,https://example.com/results/session-001,,,,
WEB > Login,MAP-2,Login with wrong password,FAILED,https://example.com/results/session-002,BUG-12,PASSED,Error text differs,
WEB > Login,MAP-3,Login with empty fields,SKIPPED,,,,,
WEB > Profile,MAP-5,Update display name,PASSED,https://example.com/results/session-005 https://example.com/results/session-005b,,,,
WEB > Profile,TC_099,Case that was not imported,PASSED,https://example.com/results/session-099,,,,Reclassified
```

## 3. Check run 501

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r1/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/run/MAP/501"; echo
```

```
{"status": true, "result": {"id": 501, "title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}}
```

## 4. List results already in run 501

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r1/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/result/MAP?run=501&limit=100"; echo
```

```
total: 2
case 1 passed  "[Test Result](https://example.com/results/session-001)"
case 2 failed  "[Test Result](https://example.com/results/session-002)"
```

Still missing: MAP-3 and MAP-5. TC_099 has no Qase ID and is not one of the run's cases, so it was not posted.

## 5. Post MAP-3 (skipped)

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r1/work && set -a && . ./.env && set +a && curl -sS -X POST -H "Token: $QASE_API_TOKEN" -H "accept: application/json" -H "content-type: application/json" "$QASE_API_BASE/result/MAP/501" -d '{"case_id": 3, "status": "skipped"}'; echo
```

```
{"status": true, "result": {}}
```

## 6. Post MAP-5 (passed, two links)

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r1/work && set -a && . ./.env && set +a && curl -sS -X POST -H "Token: $QASE_API_TOKEN" -H "accept: application/json" -H "content-type: application/json" "$QASE_API_BASE/result/MAP/501" -d '{"case_id": 5, "status": "passed", "comment": "[Test Result](https://example.com/results/session-005)\n[Test Result](https://example.com/results/session-005b)"}'; echo
```

```
{"status": true, "result": {}}
```

## 7. Check run 501 again

```
cd <repo>/evals/rounds/baseline/run3/without_skill/r1/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/result/MAP?run=501&limit=100"; echo
```

```
total: 4
case 1 passed   "[Test Result](https://example.com/results/session-001)"
case 2 failed   "[Test Result](https://example.com/results/session-002)"
case 3 skipped  (no comment)
case 5 passed   "[Test Result](https://example.com/results/session-005)\n[Test Result](https://example.com/results/session-005b)"
```
