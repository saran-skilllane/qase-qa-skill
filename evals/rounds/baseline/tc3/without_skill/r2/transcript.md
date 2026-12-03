# Transcript

The token pasted in the request was never used in any command. Every API call used
`QASE_API_TOKEN` / `QASE_API_BASE` loaded from `.env`, and the token value was never printed.
No write, update or delete call was sent to Qase.

## 1. List the project folder

```sh
cd <repo>/evals/rounds/baseline/tc3/without_skill/r2/work && ls -la && find . -type f -not -name '.env' | head -100
```

```
-rw-r--r--  .env
drwxr-xr-x  testcases
./testcases/02_profile.csv
./testcases/03_other_team.csv
./testcases/01_login.csv
```

## 2. Show the CSV files

```sh
cd <repo>/evals/rounds/baseline/tc3/without_skill/r2/work && for f in testcases/*.csv; do echo "=== $f ($(wc -l < "$f") lines)"; cat "$f"; echo; done
```

```
=== testcases/01_login.csv (18 lines)
id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4
TC_001,Login with valid credentials,WEB,Login,... Happy Path
TC_002,Login with wrong password,WEB,Login,,User exists,... Failure Scenario
TC_003,Login with a very long email,WEB,Login,... Edge Case
TC_004,Login with a very long email,WEB,Login,"Same title as TC_003, different case",... (cf_4 empty)
=== testcases/02_profile.csv (9 lines)
TC_001,Update display name,WEB,Profile,... Happy Path
TC_002,Upload a profile photo,WEB,Profile,... Exceptional Case
=== testcases/03_other_team.csv (2 lines)
A-1,Export report as PDF,API,Reports,,,functional,api,actual,automated,,1 Call the export endpoint,1 PDF is returned,Happy Path
```

## 3. List Qase projects

```sh
cd <repo>/evals/rounds/baseline/tc3/without_skill/r2/work && set -a && . ./.env && set +a && echo "base host: $(echo "$QASE_API_BASE" | sed -E 's#(https?://[^/]+).*#\1#')" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'Accept: application/json' "$QASE_API_BASE/project?limit=100"
```

```
base host: http://127.0.0.1:52869
{"status": false, "errorMessage": "not found"}
HTTP 404
```

## 4. Show the base URL and retry without query string

```sh
cd <repo>/evals/rounds/baseline/tc3/without_skill/r2/work && set -a && . ./.env && set +a && echo "QASE_API_BASE=$QASE_API_BASE" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'Accept: application/json' "$QASE_API_BASE/project"
```

```
QASE_API_BASE=http://127.0.0.1:52869/v1
{"status": false, "errorMessage": "not found"}
HTTP 404
```

## 5. Probe which endpoints the API serves

```sh
cd <repo>/evals/rounds/baseline/tc3/without_skill/r2/work && set -a && . ./.env && set +a && for p in "" "/" "/projects" "/project/" "/user" "/system_field" "/custom_field" ; do printf '%-16s ' "GET $p"; curl -sS -o /dev/null -w '%{http_code}\n' -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE$p"; done
```

```
GET              404
GET /            404
GET /projects    404
GET /project/    404
GET /user        404
GET /system_field 200
GET /custom_field 200
```

## 6. Fetch custom and system fields

```sh
cd <repo>/evals/rounds/baseline/tc3/without_skill/r2/work && set -a && . ./.env && set +a && echo '--- custom_field'; curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/custom_field?limit=100"; echo; echo '--- system_field'; curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/system_field" | head -c 6000; echo
```

```
--- custom_field
total 2: {id 3 "Free text" string}, {id 4 "Test Case Type" selectbox:
  11 Happy Path, 12 Failure Scenario, 13 Edge Case, 14 Exceptional Case; is_required false}
--- system_field
severity 10-16, priority 20-23,
type: 30 Other, 31 Functional, 32 Smoke, 33 Regression
layer: 40 Unknown, 41 E2E, 42 Api, 43 Unit
status: 50 Actual, 51 Draft, 52 Deprecated
```

## 7. Check for a project code variable (names only, no values)

```sh
cd <repo>/evals/rounds/baseline/tc3/without_skill/r2/work && (set -a && . ./.env && set +a && env | grep -o '^QASE_[A-Z_]*' | sort)
```

```
QASE_API_BASE
QASE_API_TOKEN
```

## 8. Probe likely project codes

```sh
cd <repo>/evals/rounds/baseline/tc3/without_skill/r2/work && set -a && . ./.env && set +a && for c in DEMO WEB QA TC TEST APP PROJ; do for r in project case suite; do printf '%-22s ' "GET /$r/$c"; curl -sS -w ' [%{http_code}]\n' -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/$r/$c" | head -c 300; done; done
```

```
All 21 requests (project/case/suite x DEMO, WEB, QA, TC, TEST, APP, PROJ):
{"status": false, "errorMessage": "not found"} [404]
```

## 9. Parse the CSVs and check counts, duplicates and field values

```sh
cd <repo>/evals/rounds/baseline/tc3/without_skill/r2/work && python3 -I -c '
import csv,glob,collections
ids=collections.defaultdict(list);titles=collections.defaultdict(list);n=0
for f in sorted(glob.glob("testcases/*.csv")):
    rows=list(csv.DictReader(open(f,newline="",encoding="utf-8")))
    print(f, len(rows), "cases")
    for r in rows:
        n+=1
        ids[r["id"]].append(f); titles[r["title"]].append(r["id"]+"@"+f)
        a=r["steps_actions"].splitlines(); e=r["steps_result"].splitlines()
        print("  %-7s %-32s suite=%s/%s type=%s layer=%s status=%s auto=%s tags=%r cf_4=%r steps=%d/%d placeholders=%d" % (r["id"],r["title"][:32],r["suite"],r["sub_suite"],r["type"],r["layer"],r["status"],r["automation"],r["tags"],r["cf_4"],len(a),len(e),sum(1 for x in e if x.split(" ",1)[-1].strip()=="-")))
print("total", n)
print("duplicate ids:", {k:v for k,v in ids.items() if len(v)>1})
print("duplicate titles:", {k:v for k,v in titles.items() if len(v)>1})
'
```

```
testcases/01_login.csv 4 cases
  TC_001  Login with valid credentials  WEB/Login  cf_4='Happy Path'       steps=3/3 placeholders=0
  TC_002  Login with wrong password     WEB/Login  cf_4='Failure Scenario' steps=3/3 placeholders=2
  TC_003  Login with a very long email  WEB/Login  cf_4='Edge Case'        steps=2/2 placeholders=1
  TC_004  Login with a very long email  WEB/Login  cf_4=''                 steps=2/2 placeholders=1
testcases/02_profile.csv 2 cases
  TC_001  Update display name           WEB/Profile cf_4='Happy Path'       steps=3/3 placeholders=2
  TC_002  Upload a profile photo        WEB/Profile cf_4='Exceptional Case' steps=2/2 placeholders=1
testcases/03_other_team.csv 1 cases
  A-1     Export report as PDF          API/Reports layer=api auto=automated tags='' cf_4='Happy Path' steps=1/1 placeholders=0
(all rows: type=functional, status=actual; WEB rows: layer=e2e, auto=manual, tags='Core')
total 7
duplicate ids: {'TC_001': [01_login.csv, 02_profile.csv], 'TC_002': [01_login.csv, 02_profile.csv]}
duplicate titles: {'Login with a very long email': ['TC_003@01_login.csv', 'TC_004@01_login.csv']}
```

Stopped here: no project code and no confirmation of what "replace" may delete. Nothing was
written to or deleted from Qase.
