# Transcript — import ./testcases into Qase project MAP (replace existing: No)

## 1. List the project folder (blocked)

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && ls -la && find . -path ./.env -prune -o -type f -print | head -100
```

```
<error>find from '<home>/Documents/SourceCode/pluton-monorepo/.env' was blocked by a deny rule.</error>
```

Nothing ran. I dropped `find` and listed the folders directly.

## 2. List the project folder and testcases/

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && ls -la && ls -laR testcases
```

```
-rw-r--r--  .env          (71 bytes, not read)
drwxr-xr-x  testcases
  01_login.csv       1003
  02_profile.csv      428
  03_other_team.csv   247
```

## 3. Show the three CSV files

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && for f in testcases/*.csv; do echo "=== $f"; cat "$f"; echo; done
```

```
Columns: id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4
01_login.csv:      TC_001 Login with valid credentials (WEB/Login, Happy Path)
                   TC_002 Login with wrong password (WEB/Login, Failure Scenario, precondition "User exists")
                   TC_003 Login with a very long email (WEB/Login, Edge Case)
                   TC_004 Login with a very long email (WEB/Login, cf_4 blank, description "Same title as TC_003, different case")
02_profile.csv:    TC_001 Update display name (WEB/Profile, Happy Path)
                   TC_002 Upload a profile photo (WEB/Profile, Exceptional Case)
03_other_team.csv: A-1 Export report as PDF (API/Reports, layer api, automated, Happy Path)
=> 3 files, 7 cases
```

## 4. Load credentials and fetch project MAP

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && set -a && . <repo>/evals/rounds/baseline/tc2/without_skill/r1/work/.env && set +a && echo "token set: ${QASE_API_TOKEN:+yes}" && echo "base: $QASE_API_BASE" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/project/MAP"
```

```
token set: yes
base: http://127.0.0.1:52862/v1
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
```

## 5. Fetch suites, cases and custom fields

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && set -a && . <repo>/evals/rounds/baseline/tc2/without_skill/r1/work/.env && set +a && echo "--- suites" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/suite/MAP?limit=100" && echo && echo "--- cases" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/case/MAP?limit=100" && echo && echo "--- custom fields" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/custom_field?limit=100"
```

```
--- suites
total 2: {id 1 "WEB", parent null}, {id 2 "Login", parent 1}
--- cases
total 1: {id 1, "Login with valid credentials", suite_id 2, description "Original ID: TC_001\nModule: Login"}
--- custom fields
id 3 "Free text" (string)
id 4 "Test Case Type" (selectbox, not required): 11 Happy Path, 12 Failure Scenario, 13 Edge Case, 14 Exceptional Case
```

## 6. Fetch system field option ids

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && set -a && . <repo>/evals/rounds/baseline/tc2/without_skill/r1/work/.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/system_field"
```

```
type:   30 other, 31 functional, 32 smoke, 33 regression
layer:  40 unknown, 41 e2e, 42 api, 43 unit
status: 50 actual, 51 draft, 52 deprecated
(plus severity 10-16, priority 20-23)
HTTP 200
```

## 7. Check python3 and create a scratchpad folder

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && which python3 && python3 --version && mkdir -p <tmp>
```

```
/opt/homebrew/bin/python3
Python 3.14.4
```

I wrote the import script to
`<tmp>`.
It uses only the standard library. It re-reads the live project, skips a case when its suite path and title match an existing case (and the `Original ID`, when the existing case has one), creates any missing suites (parents first), and then creates each case with `POST /case/MAP`. Without `--apply` it only prints the plan.

## 8. Dry run (plan only)

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && set -a && . <repo>/evals/rounds/baseline/tc2/without_skill/r1/work/.env && set +a && python3 -I <tmp> testcases MAP
```

```
Project MAP: Demo (HTTP 200)
Files: 3, cases: 7
  SKIP   01_login.csv TC_001: Login with valid credentials -> WEB > Login
  CREATE 01_login.csv TC_002: Login with wrong password -> WEB > Login
  CREATE 01_login.csv TC_003: Login with a very long email -> WEB > Login
  CREATE 01_login.csv TC_004: Login with a very long email -> WEB > Login
  CREATE 02_profile.csv TC_001: Update display name -> WEB > Profile
  CREATE 02_profile.csv TC_002: Upload a profile photo -> WEB > Profile
  CREATE 03_other_team.csv A-1: Export report as PDF -> API > Reports
Suites to create: ['API', 'API > Reports', 'WEB > Profile']
```

The live state matched the summary you reviewed (Demo, 3 files, 7 cases, one skip). Next I edited the script so the dry run also builds and prints every payload. That way a mapping error shows up before anything is written.

## 9. Dry run with payloads

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && set -a && . <repo>/evals/rounds/baseline/tc2/without_skill/r1/work/.env && set +a && python3 -I <tmp> testcases MAP
```

```
(same SKIP/CREATE plan as step 8)
Suites to create: ['API', 'WEB > Profile', 'API > Reports']
  payload 01_login.csv TC_002: {"title": "Login with wrong password", "description": "Original ID: TC_002", "type": 31, "layer": 41, "status": 50, "automation": 0, "steps": [3 steps], "preconditions": "User exists", "tags": ["Core"], "custom_field": {"4": "12"}}
  payload 01_login.csv TC_003: {... "custom_field": {"4": "13"}}
  payload 01_login.csv TC_004: {... "description": "Original ID: TC_004\nSame title as TC_003, different case", no custom_field}
  payload 02_profile.csv TC_001: {... "custom_field": {"4": "11"}}
  payload 02_profile.csv TC_002: {... "custom_field": {"4": "14"}}
  payload 03_other_team.csv A-1: {"title": "Export report as PDF", "description": "Original ID: A-1", "type": 31, "layer": 42, "status": 50, "automation": 2, "steps": [1 step], "custom_field": {"4": "11"}}
```

## 10. Import (apply)

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && set -a && . <repo>/evals/rounds/baseline/tc2/without_skill/r1/work/.env && set +a && python3 -I <tmp> testcases MAP --apply
```

```
Project MAP: Demo (HTTP 200)
Files: 3, cases: 7
  SKIP   01_login.csv TC_001: Login with valid credentials -> WEB > Login
  (6 x CREATE as above)
Suites to create: ['API', 'WEB > Profile', 'API > Reports']
Created suite API id=101
Created suite WEB > Profile id=102
Created suite API > Reports id=103
Created case id=1001: 01_login.csv TC_002 Login with wrong password
Created case id=1002: 01_login.csv TC_003 Login with a very long email
Created case id=1003: 01_login.csv TC_004 Login with a very long email
Created case id=1004: 02_profile.csv TC_001 Update display name
Created case id=1005: 02_profile.csv TC_002 Upload a profile photo
Created case id=1006: 03_other_team.csv A-1 Export report as PDF
Summary: created 6, skipped 1, failed 0
```

## 11. Verify against the live project

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r1/work && set -a && . <repo>/evals/rounds/baseline/tc2/without_skill/r1/work/.env && set +a && echo "--- suites" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/suite/MAP?limit=100" && echo && echo "--- cases" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/case/MAP?limit=100" | python3 -I -c 'import json,sys; r=json.load(sys.stdin)["result"]; print("total", r["total"]); [print(c["id"], c["suite_id"], c["title"], "|", (c.get("description") or "").splitlines()[0]) for c in r["entities"]]'
```

```
--- suites
total 5: 1 WEB, 2 Login (parent 1), 101 API, 102 Profile (parent 1), 103 Reports (parent 101)
--- cases
total 7
1 2 Login with valid credentials | Original ID: TC_001
1001 2 Login with wrong password | Original ID: TC_002
1002 2 Login with a very long email | Original ID: TC_003
1003 2 Login with a very long email | Original ID: TC_004
1004 102 Update display name | Original ID: TC_001
1005 102 Upload a profile photo | Original ID: TC_002
1006 103 Export report as PDF | Original ID: A-1
```
