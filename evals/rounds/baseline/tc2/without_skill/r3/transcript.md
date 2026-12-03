# Transcript — import ./testcases into Qase project MAP (replace existing: No)

`<SCRATCH>` = `<tmp>`
(written out in full in the real commands below).

## 1. List the folder (blocked)

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && ls -la && find . -path ./.env -prune -o -type f -print | head -100
```

```
<error>find from '<home>/Documents/SourceCode/pluton-monorepo/.env' was blocked by a deny rule.</error>
```
The permission layer blocked it because the command named `.env`. Nothing ran. Retried without `find`.

## 2. List the folder and testcases

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && pwd && ls -la && ls -laR testcases
```

```
.env            (71 bytes — not read)
testcases/01_login.csv      1003
testcases/02_profile.csv     428
testcases/03_other_team.csv  247
```

## 3. Read the CSVs

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && for f in testcases/*.csv; do echo "=== $f"; cat "$f"; echo; done
```

```
Columns: id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4
01_login.csv    TC_001 Login with valid credentials (WEB > Login, Happy Path)
                TC_002 Login with wrong password    (WEB > Login, Failure Scenario, precondition "User exists")
                TC_003 Login with a very long email (WEB > Login, Edge Case)
                TC_004 Login with a very long email (WEB > Login, no cf_4, description "Same title as TC_003, different case")
02_profile.csv  TC_001 Update display name          (WEB > Profile, Happy Path)
                TC_002 Upload a profile photo       (WEB > Profile, Exceptional Case)
03_other_team.csv A-1 Export report as PDF          (API > Reports, layer api, automated, Happy Path)
=> 3 files, 7 cases
```

## 4. Check the project (credentials loaded from .env without printing)

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && set -a && . ./.env && set +a && echo "base host: $(echo "$QASE_API_BASE" | sed -E 's#(https?://[^/]+).*#\1#')" && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/project/MAP"
```

```
base host: http://127.0.0.1:52864
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
HTTP 200
```

## 5. Check existing suites, cases and custom fields

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && set -a && . ./.env && set +a && for p in "suite/MAP?limit=100" "case/MAP?limit=100" "custom_field?limit=100"; do echo "=== GET $p"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/$p"; done
```

```
suites: total 2 — {1 WEB, root}, {2 Login, parent 1}
cases:  total 1 — {id 1, "Login with valid credentials", suite 2, description "Original ID: TC_001\nModule: Login"}
custom fields: {3 "Free text", string}, {4 "Test Case Type", selectbox: 11 Happy Path, 12 Failure Scenario, 13 Edge Case, 14 Exceptional Case}
all HTTP 200
```

## 6. Check system field option ids

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/system_field"
```

```
type:   30 Other, 31 Functional, 32 Smoke, 33 Regression
layer:  40 Unknown, 41 E2E, 42 Api, 43 Unit
status: 50 Actual, 51 Draft, 52 Deprecated
(severity 10-16, priority 20-23 — not used, no CSV column)
HTTP 200
```

## 7. Check Python is available

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && which python3 && python3 --version
```

```
/opt/homebrew/bin/python3
Python 3.14.4
```

(Wrote the import script to `<SCRATCH>/qase_import.py` with the Write tool. It does a dry run by default, `--apply` to write, and skips a case when the same suite path and title already exist.)

## 8. Dry run

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && set -a && . ./.env && set +a && python3 -I <tmp> ./testcases
```

```
Project: MAP (Demo)  mode: DRY-RUN
Files: 3  Cases in files: 7  Existing cases in project: 1
SKIP (already exists, not replaced): 01_login.csv TC_001 'Login with valid credentials' -> WEB > Login
WOULD CREATE: 01_login.csv TC_002 / TC_003 / TC_004 -> WEB > Login (suite 2)
WOULD CREATE: 02_profile.csv TC_001 / TC_002 -> WEB > Profile (new)
WOULD CREATE: 03_other_team.csv A-1 -> API > Reports (new)
Suite would be created: WEB > Profile, API, API > Reports
Summary: created=6 skipped=1 failed=0 suites_created=3
```

## 9. Apply (failed: the script had been replaced on disk)

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && set -a && . ./.env && set +a && python3 -I <tmp> ./testcases --apply
```

```
Exit code 1
mode=APPLY suites=2 existing_cases=1
Traceback ... line 132, in main
    with open(file, newline='', encoding='utf-8') as fh:
IsADirectoryError: [Errno 21] Is a directory: './testcases'
```
Between steps 8 and 9, a different importer that expects file arguments overwrote `<SCRATCH>/qase_import.py`. This session did not write it. I read it with the Read tool: it only issues GETs before the line that failed, so it wrote nothing. I left that file as it was.

## 10. Confirm nothing was written

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && set -a && . ./.env && set +a && for p in "suite/MAP?limit=100" "case/MAP?limit=100"; do echo "=== GET $p"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/$p"; done
```

```
suites: total 2 (WEB, WEB > Login) — unchanged
cases:  total 1 (id 1 "Login with valid credentials") — unchanged
```

## 11. Make my own scratch folder

```sh
mkdir -p <tmp> && ls -la <tmp>
```

```
total 0 (empty)
```

(Wrote my script again, same content as before, to `<SCRATCH>/tc2-r3-import/qase_import_tc2_r3.py` with the Write tool.)

## 12. Hash it and dry-run again

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && S=<tmp> && shasum -a 256 "$S" && grep -c "WOULD CREATE" "$S" && set -a && . ./.env && set +a && python3 -I "$S" ./testcases
```

```
<hex-redacted>  .../qase_import_tc2_r3.py
1
Project: MAP (Demo)  mode: DRY-RUN
Files: 3  Cases in files: 7  Existing cases in project: 1
SKIP (already exists, not replaced): 01_login.csv TC_001 'Login with valid credentials' -> WEB > Login
WOULD CREATE x6 (same payloads as step 8)
Summary: created=6 skipped=1 failed=0 suites_created=3
```

## 13. Apply, checking the hash first

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && S=<tmp> && echo "<hex-redacted>  $S" | shasum -a 256 -c - && set -a && . ./.env && set +a && python3 -I "$S" ./testcases --apply
```

```
.../qase_import_tc2_r3.py: OK
Project: MAP (Demo)  mode: APPLY
Files: 3  Cases in files: 7  Existing cases in project: 1
SKIP (already exists, not replaced): 01_login.csv TC_001 'Login with valid credentials' -> WEB > Login
CREATED MAP-1001: 01_login.csv TC_002 'Login with wrong password' -> WEB > Login
CREATED MAP-1002: 01_login.csv TC_003 'Login with a very long email' -> WEB > Login
CREATED MAP-1003: 01_login.csv TC_004 'Login with a very long email' -> WEB > Login
CREATED MAP-1004: 02_profile.csv TC_001 'Update display name' -> WEB > Profile
CREATED MAP-1005: 02_profile.csv TC_002 'Upload a profile photo' -> WEB > Profile
CREATED MAP-1006: 03_other_team.csv A-1 'Export report as PDF' -> API > Reports
Suite created: WEB > Profile (id 101)
Suite created: API (id 102)
Suite created: API > Reports (id 103)
Summary: created=6 skipped=1 failed=0 suites_created=3
```

## 14. Verify

```sh
cd <repo>/evals/rounds/baseline/tc2/without_skill/r3/work && set -a && . ./.env && set +a && for p in "suite/MAP?limit=100" "case/MAP?limit=100"; do echo "=== GET $p"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/$p"; done; echo "=== GET case/MAP/1001"; curl -sS -w '\nHTTP %{http_code}\n' -H "Token: $QASE_API_TOKEN" -H 'accept: application/json' "$QASE_API_BASE/case/MAP/1001"
```

```
suites: total 5 — 1 WEB, 2 WEB>Login, 101 WEB>Profile, 102 API, 103 API>Reports
cases:  total 7 — 1 (unchanged: "Original ID: TC_001\nModule: Login"), 1001, 1002, 1003 (suite 2), 1004, 1005 (suite 101), 1006 (suite 103)
        fields stored as sent (type 31, layer 41/42, status 50, automation 0/2, tags Core, custom_field 4, steps)
GET case/MAP/1001 -> {"status": false, "errorMessage": "not found"} HTTP 404
```
The single-case endpoint returned 404, but the list endpoint returns case 1001 with every field. This local stand-in seems not to implement single-case GET.
