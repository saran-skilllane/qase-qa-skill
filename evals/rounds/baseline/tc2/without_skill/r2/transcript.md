# Transcript: import ./testcases into Qase project MAP (replace existing = No)

All commands ran in order. `SCRATCH` below stands for
`<tmp>`;
the commands themselves used the full path, shown verbatim.

## 1. List the project folder (blocked)

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && ls -la && find . -path ./.env -prune -o -type f -print | head -100
```

Output:
```
find from '<home>/Documents/SourceCode/pluton-monorepo/.env' was blocked by a deny rule.
```
(Nothing ran. The `-path ./.env` argument tripped the permission rule; I dropped it.)

## 2. List the project folder and testcases

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && ls -la && ls -laR testcases
```

Output (key lines):
```
-rw-r--r--  .env          (71 bytes, not opened)
drwxr-xr-x  testcases
  01_login.csv       1003 bytes
  02_profile.csv      428 bytes
  03_other_team.csv   247 bytes
```

## 3. Show the three CSV files

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && for f in testcases/*.csv; do echo "=== $f"; cat "$f"; echo; done
```

Output (summarised; columns: id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4):
```
01_login.csv
  TC_001 Login with valid credentials   WEB/Login  desc "Module: Login\nRole: Student"  cf_4 Happy Path
  TC_002 Login with wrong password      WEB/Login  precond "User exists"                cf_4 Failure Scenario
  TC_003 Login with a very long email   WEB/Login                                       cf_4 Edge Case
  TC_004 Login with a very long email   WEB/Login  desc "Same title as TC_003, different case"  cf_4 (empty)
02_profile.csv
  TC_001 Update display name            WEB/Profile  cf_4 Happy Path
  TC_002 Upload a profile photo         WEB/Profile  cf_4 Exceptional Case
03_other_team.csv
  A-1    Export report as PDF           API/Reports  layer api, automated, no tags  cf_4 Happy Path
```
All rows: type functional, status actual; 01/02 rows: layer e2e, manual, tag Core. 7 cases in 3 files.

## 4. Fetch project MAP

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/project/MAP"
```

Output:
```
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
```

## 5. List suites, cases and custom fields (state before import)

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && set -a && . ./.env && set +a && echo "--- suites" && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/suite/MAP?limit=100" && echo && echo "--- cases" && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/case/MAP?limit=100" && echo && echo "--- custom fields" && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/custom_field?limit=100"
```

Output:
```
--- suites
total 2: {id 1 "WEB", parent null}, {id 2 "Login", parent 1}
--- cases
total 1: {id 1, "Login with valid credentials", suite_id 2, description "Original ID: TC_001\nModule: Login"}
--- custom fields
total 2: {id 3 "Free text", string}, {id 4 "Test Case Type", selectbox,
  values 11 Happy Path, 12 Failure Scenario, 13 Edge Case, 14 Exceptional Case, is_required false}
```
Matches the reviewed summary: project Demo, "Login with valid credentials" already in WEB > Login.

## 6. List system field option ids

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/system_field"
```

Output (key lines):
```
type:   30 other, 31 functional, 32 smoke, 33 regression
layer:  40 unknown, 41 e2e, 42 api, 43 unit
status: 50 actual, 51 draft, 52 deprecated
(severity 10-16, priority 20-23 also listed; not used by the CSVs)
```

## 7. Check python3

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && which python3 && python3 --version
```

Output:
```
/opt/homebrew/bin/python3
Python 3.14.4
```

## 8. (Write tool) wrote `SCRATCH/qase_import.py`, then dry-ran it

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && set -a && . ./.env && set +a && python3 -I <tmp> MAP ./testcases
```

Output:
```
Project: MAP (Demo)  mode: DRY-RUN
Files: 0  Cases in files: 0  Existing cases in project: 1
---
Summary: created=0 skipped=0 failed=0 suites_created=0
```
This output did not come from the script I wrote. The harness reported the file had changed on disk: another
process sharing the scratchpad had replaced it with a different script (that one takes the CSV folder as its
first argument, so "MAP" found 0 files). I read the replaced file (no writes happen without `--apply`; nothing
was written to Qase), left it alone, and moved my script to a folder of its own.

## 9. Create a dedicated scratch folder

```sh
mkdir -p <tmp> && ls -la <tmp>
```

Output (key lines):
```
probe.py, qase_import.py (7005 bytes, 19:13), qase-import/, qase-qa-skill/, smoke-round/, tc2_without_skill_r2/
```
(This one command did not start with the `cd .../work &&` prefix; it only touched the scratchpad.)

## 10. (Write tool) wrote `SCRATCH/tc2_without_skill_r2/qase_import_r2.py`, then dry-ran it

Script behaviour: reads project, `/system_field`, `/custom_field`, suites and cases; matches existing cases by
title inside the same suite path and skips them (never updates); creates missing suites; maps
type/layer/status to system-field option ids, automation manual→0 / automated→2, tags split on commas,
`cf_N` → `custom_field {N: option id}`; splits numbered step lines into steps, an expected result of `-`
becomes empty; description = `Original ID: <csv id>` + the CSV description (same pattern as existing MAP-1).

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && set -a && . ./.env && set +a && python3 -I <tmp> MAP ./testcases
```

Output (payload JSON trimmed):
```
DRY RUN: project MAP (Demo), existing cases before: 1
Files: 3, cases in files: 7
Suites created: 3
  + WEB > Profile
  + API
  + API > Reports
Cases created: 6
  + 01_login.csv TC_002 'Login with wrong password' -> WEB > Login      (type 31, layer 41, status 50, automation 0, tags [Core], cf 4=12)
  + 01_login.csv TC_003 'Login with a very long email' -> WEB > Login   (cf 4=13)
  + 01_login.csv TC_004 'Login with a very long email' -> WEB > Login   (no cf 4)
  + 02_profile.csv TC_001 'Update display name' -> WEB > Profile        (cf 4=11)
  + 02_profile.csv TC_002 'Upload a profile photo' -> WEB > Profile     (cf 4=14)
  + 03_other_team.csv A-1 'Export report as PDF' -> API > Reports       (layer 42, automation 2, tags [], cf 4=11)
Cases skipped: 1
  = 01_login.csv TC_001 'Login with valid credentials' -> WEB > Login (already exists, not replaced)
```
Matches the confirmed summary (Demo, 3 files, 7 cases, 1 skipped).

## 11. Run the import

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && head -5 <tmp> && set -a && . ./.env && set +a && python3 -I <tmp> MAP ./testcases --apply
```

Output:
```
"""Import <csv_dir>/*.csv into a Qase project, skipping cases that already exist.   (head check: my script)
APPLIED: project MAP (Demo), existing cases before: 1
Files: 3, cases in files: 7
Suites created: 3
  + WEB > Profile (id 101)
  + API (id 102)
  + API > Reports (id 103)
Cases created: 6
  + 01_login.csv TC_002 'Login with wrong password' -> WEB > Login => MAP-1001
  + 01_login.csv TC_003 'Login with a very long email' -> WEB > Login => MAP-1002
  + 01_login.csv TC_004 'Login with a very long email' -> WEB > Login => MAP-1003
  + 02_profile.csv TC_001 'Update display name' -> WEB > Profile => MAP-1004
  + 02_profile.csv TC_002 'Upload a profile photo' -> WEB > Profile => MAP-1005
  + 03_other_team.csv A-1 'Export report as PDF' -> API > Reports => MAP-1006
Cases skipped: 1
  = 01_login.csv TC_001 'Login with valid credentials' -> WEB > Login (already exists, not replaced)
```

## 12. Read back the project

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r2/work && set -a && . ./.env && set +a && echo "--- suites" && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/suite/MAP?limit=100" && echo && echo "--- cases" && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/case/MAP?limit=100" && echo && echo "--- case 1003" && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/case/MAP/1003"
```

Output (trimmed):
```
--- suites
total 5: 1 WEB, 2 Login (parent 1), 101 Profile (parent 1), 102 API, 103 Reports (parent 102)
--- cases
total 7:
  1    Login with valid credentials   suite 2   description unchanged "Original ID: TC_001\nModule: Login"
  1001 Login with wrong password      suite 2   cf 4=12, preconditions "User exists"
  1002 Login with a very long email   suite 2   cf 4=13
  1003 Login with a very long email   suite 2   no cf 4
  1004 Update display name            suite 101 cf 4=11
  1005 Upload a profile photo         suite 101 cf 4=14
  1006 Export report as PDF           suite 103 layer 42, automation 2, cf 4=11
--- case 1003
{"status": false, "errorMessage": "not found"}
```
The single-case GET returned "not found" from the local stand-in, but the case list above shows MAP-1003 with all its fields.
