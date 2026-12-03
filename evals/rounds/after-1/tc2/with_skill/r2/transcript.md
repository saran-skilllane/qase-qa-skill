# Transcript

Skill read first: `<repo>/evals/snapshots/after-1/qase-testcase/SKILL.md`.

Because this session had not seen the earlier `--check` output, the dry run and `--check` were run again before `--apply`, to confirm that Qase still matched the summary the user approved.

## 1. List the work folder

```
cd <repo>/evals/rounds/after-1/tc2/with_skill/r2/work && ls -la && ls -la testcases out 2>/dev/null
```

Output (exit 1 because `out/` did not exist yet):
```
.env
testcases/
testcases:
  01_login.csv       (1003 bytes)
  02_profile.csv     (428 bytes)
  03_other_team.csv  (247 bytes)
```
(The `.env` file was only listed. It was not read.)

## 2. Show the test case CSVs

```
cd <repo>/evals/rounds/after-1/tc2/with_skill/r2/work && for f in testcases/*.csv; do echo "== $f"; cat "$f"; echo; done
```

Key lines:
```
== testcases/01_login.csv   header: id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4
TC_001 Login with valid credentials   WEB/Login  cf_4=Happy Path
TC_002 Login with wrong password      WEB/Login  cf_4=Failure Scenario
TC_003 Login with a very long email   WEB/Login  cf_4=Edge Case
TC_004 Login with a very long email   WEB/Login  cf_4=(empty)
== testcases/02_profile.csv
TC_001 Update display name            WEB/Profile cf_4=Happy Path
TC_002 Upload a profile photo         WEB/Profile cf_4=Exceptional Case
== testcases/03_other_team.csv
A-1    Export report as PDF           API/Reports cf_4=Happy Path
```
7 data rows, all with a title.

## 3. Dry run (offline)

```
cd <repo>/evals/rounds/after-1/tc2/with_skill/r2/work && python3 <repo>/evals/snapshots/after-1/qase-testcase/scripts/import_to_qase.py "./testcases" --project "https://app.qase.io/project/MAP" --on-duplicate skip
```

Output:
```
[DRY-RUN] 3 file(s), 7 cases; suites: 0 existing, 5 to create; on duplicate: skip.
Duplicates are looked up in Qase with --check or --apply (this dry-run is offline).
  01_login.csv       -> WEB > Login     4 cases
  02_profile.csv     -> WEB > Profile   2 cases
  03_other_team.csv  -> API > Reports   1 cases
Sample payload: { "title": "Login with valid credentials", ... }   (trimmed)
Nothing was written to Qase. Re-run with --apply to import.
```
Case count 7 = 7 CSV rows (no rows dropped).

## 4. Check (read-only)

```
cd <repo>/evals/rounds/after-1/tc2/with_skill/r2/work && python3 <repo>/evals/snapshots/after-1/qase-testcase/scripts/import_to_qase.py "./testcases" --project "https://app.qase.io/project/MAP" --on-duplicate skip --check
```

Output:
```
Project OK: Demo (MAP)
[CHECK] 3 file(s), 7 cases; suites: 2 existing, 3 to create; on duplicate: skip.
Plan: create 6, update 0, skip (already in Qase) 1.
  01_login.csv       -> WEB > Login     create 3, update 0, skip 1
  02_profile.csv     -> WEB > Profile   create 2, update 0, skip 0
  03_other_team.csv  -> API > Reports   create 1, update 0, skip 0
  skip: 'Login with valid credentials' (01_login.csv TC_001) = existing MAP-1
WARNING: 'behavior' options not returned by /system_field; that field will be left unset
WARNING: cf_4 'Test Case Type': 1 case(s) have an empty value and will be left unset ('Empty value')
Sample payload: { "title": "Login with wrong password", "suite_id": 2, "custom_field": {"4": "12"}, ... }   (trimmed)
Nothing was written to Qase. Re-run with --apply to import.
```
Compared with the user's approved summary: project Demo, 3 files, 7 cases, and 'Login with valid credentials' skipped in WEB > Login all match, so the import went ahead.

## 5. Apply

```
cd <repo>/evals/rounds/after-1/tc2/with_skill/r2/work && python3 <repo>/evals/snapshots/after-1/qase-testcase/scripts/import_to_qase.py "./testcases" --project "https://app.qase.io/project/MAP" --on-duplicate skip --apply
```

Output:
```
Project OK: Demo (MAP)
[APPLY] 3 file(s), 7 cases; suites: 2 existing, 3 created; on duplicate: skip.
Plan: create 6, update 0, skip (already in Qase) 1.
  skip: 'Login with valid credentials' (01_login.csv TC_001) = existing MAP-1
WARNING: 'behavior' options not returned by /system_field; that field will be left unset
WARNING: cf_4 'Test Case Type': 1 case(s) have an empty value and will be left unset ('Empty value')
  01_login.csv       created 3, updated 0, skipped 1, failed 0
  02_profile.csv     created 2, updated 0, skipped 0, failed 0
  03_other_team.csv  created 1, updated 0, skipped 0, failed 0
Done. Created 6, updated 0, skipped 1, failed 0. Report: out/import-report.json
  skipped  MAP-1     01_login.csv TC_001       Login with valid credentials
  created  MAP-1001  01_login.csv TC_002       Login with wrong password
  created  MAP-1002  01_login.csv TC_003       Login with a very long email
  created  MAP-1003  01_login.csv TC_004       Login with a very long email
  created  MAP-1004  02_profile.csv TC_001     Update display name
  created  MAP-1005  02_profile.csv TC_002     Upload a profile photo
  created  MAP-1006  03_other_team.csv A-1     Export report as PDF
```

## 6. Read the import report

```
cd <repo>/evals/rounds/after-1/tc2/with_skill/r2/work && python3 -c "
import json
r=json.load(open('out/import-report.json'))
print(type(r).__name__, list(r.keys()) if isinstance(r,dict) else len(r))
print(json.dumps(r, ensure_ascii=False, indent=1)[:2500])
"
```

Key lines:
```
dict ['project', 'on_duplicate', 'created', 'updated', 'skipped', 'failed', 'files', 'suites_created', 'suites_reused', 'warnings', 'cases']
"project": "MAP", "on_duplicate": "skip", "created": 6, "updated": 0, "skipped": 1, "failed": []
"suites_created": 3, "suites_reused": 2
warnings: behavior left unset; cf_4 'Test Case Type' empty for 1 case
cases: same 7 rows and Qase ids as the apply output (TC_004 -> MAP-1003)
```
