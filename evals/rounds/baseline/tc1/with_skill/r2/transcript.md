# Transcript

Tool reads (not shell commands):
- Read `<repo>/evals/snapshots/baseline/qase-testcase/SKILL.md`. Step 0 answers were already in the request: path `./testcases`, project `MAP`, replace = No, so the run uses `--on-duplicate skip`.
- Read `scripts/import_to_qase.py` lines 320-579 to see how duplicates are matched (`index_existing`, `find_duplicate`) and how the plan is built.

## 1. List the work folder, test cases and skill scripts

```
cd <repo>/evals/rounds/baseline/tc1/with_skill/r2/work && ls -la && ls -la testcases && ls <repo>/evals/snapshots/baseline/qase-testcase/scripts
```

```
.env   (listed only, never read)
testcases/
  01_login.csv       1003 bytes
  02_profile.csv      428 bytes
  03_other_team.csv   247 bytes
scripts: convert_to_qase.py import_to_qase.py map_sheet_ids_to_qase.py qase_api.py qase_common.py
```

## 2. Show the test case CSVs

```
cd <repo>/evals/rounds/baseline/tc1/with_skill/r2/work && for f in testcases/*.csv; do echo "== $f"; cat "$f"; echo; done
```

```
All three files already use the Qase flat layout:
id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4
01_login.csv: TC_001 Login with valid credentials (Happy Path), TC_002 Login with wrong password (Failure Scenario),
              TC_003 Login with a very long email (Edge Case), TC_004 Login with a very long email (cf_4 empty;
              description "Same title as TC_003, different case")   -> WEB > Login
02_profile.csv: TC_001 Update display name (Happy Path), TC_002 Upload a profile photo (Exceptional Case) -> WEB > Profile
03_other_team.csv: A-1 Export report as PDF (Happy Path, automated, layer api) -> API > Reports
```

## 3. Dry run (offline)

```
cd <repo>/evals/rounds/baseline/tc1/with_skill/r2/work && python3 <repo>/evals/snapshots/baseline/qase-testcase/scripts/import_to_qase.py "./testcases" --project "https://app.qase.io/project/MAP" --on-duplicate skip
```

```
[DRY-RUN] 3 file(s), 7 cases; suites: 0 existing, 5 to create; on duplicate: skip.
Duplicates are looked up in Qase with --check or --apply (this dry-run is offline).
  01_login.csv      -> WEB > Login     4 cases
  02_profile.csv    -> WEB > Profile   2 cases
  03_other_team.csv -> API > Reports   1 cases
Sample payload: title "Login with valid credentials", description "Original ID: TC_001\nModule: Login\nRole: Student", 3 steps, custom_field 4 = <option id of 'Happy Path'>
Nothing was written to Qase. Re-run with --apply to import.
```

## 4. Check (read-only API calls)

```
cd <repo>/evals/rounds/baseline/tc1/with_skill/r2/work && python3 <repo>/evals/snapshots/baseline/qase-testcase/scripts/import_to_qase.py "./testcases" --project "https://app.qase.io/project/MAP" --check --on-duplicate skip
```

```
Project OK: Demo (MAP)
[CHECK] 3 file(s), 7 cases; suites: 2 existing, 3 to create; on duplicate: skip.
Plan: create 6, update 0, skip (already in Qase) 1.
  01_login.csv      -> WEB > Login     create 3, update 0, skip 1
  02_profile.csv    -> WEB > Profile   create 2, update 0, skip 0
  03_other_team.csv -> API > Reports   create 1, update 0, skip 0
WARNING: 'behavior' options not returned by /system_field; that field will be left unset
WARNING: cf_4 'Test Case Type': 1 case(s) have an empty value and will be left unset ('Empty value')
Sample payload: type 31, layer 41, automation 0, suite_id 2, custom_field {"4": "11"}, 3 steps
Nothing was written to Qase. Re-run with --apply to import.
```

## 5. Importer options

```
cd <repo>/evals/rounds/baseline/tc1/with_skill/r2/work && python3 <repo>/evals/snapshots/baseline/qase-testcase/scripts/import_to_qase.py --help
```

```
Options: --project --apply --check --on-duplicate {replace,skip,update} --parent-suite-id --cf-empty --send-status
         --no-id-in-description --only --batch-size --report --env-file --base-url
(no verbose flag that names the skipped case)
```

## 6. Find the duplicate-matching code

```
cd <repo>/evals/rounds/baseline/tc1/with_skill/r2/work && grep -n "def \|Original ID\|skip" <repo>/evals/snapshots/baseline/qase-testcase/scripts/import_to_qase.py | head -80
```

```
327:def index_existing(...)
338:def find_duplicate(...)   "Same title; when the incoming case has an id it must equal the existing
                              'Original ID', or the existing case has none. Each existing case matches only once."
481:    # ---- plan: create / update / skip per case
```

## 7. Confirm the client methods used for listing are GET-only

```
cd <repo>/evals/rounds/baseline/tc1/with_skill/r2/work && grep -n "def \|\"GET\"\|\"POST\"\|\"PATCH\"\|method" <repo>/evals/snapshots/baseline/qase-testcase/scripts/qase_api.py | head -50; sed -n 282,320p <repo>/evals/snapshots/baseline/qase-testcase/scripts/import_to_qase.py
```

```
get_project / get_system_fields / list_suites / list_cases -> GET (via _paginate)
create_suite / create_case / create_cases_bulk -> POST, update_case -> PATCH (not used below)
ensure_suites(..., apply=False) only lists suites, creates nothing
```

## 8. Name the existing suites and the skipped case (read-only, reuses the importer's functions)

```
cd <repo>/evals/rounds/baseline/tc1/with_skill/r2/work && python3 - <<'EOF'
import sys
from pathlib import Path
sys.path.insert(0, "<repo>/evals/snapshots/baseline/qase-testcase/scripts")
import import_to_qase as m
import qase_common as qc
qc.load_dotenv(None)
client = m.QaseClient()
code = "MAP"
cases, _, _ = m.load_cases(Path("./testcases"), None)
ids, pre, _, _ = m.ensure_suites(client, code, m.suite_paths(cases), None, False)
print("Existing suites used:", [(" > ".join(p), ids[p]) for p in sorted(pre)])
print("Suites to create:", [" > ".join(p) for p in ids if p not in pre])
cache = {}
for c in cases:
    p = tuple(c.get("suite_path") or [])
    sid = ids.get(p)
    if sid and p in pre:
        if sid not in cache:
            cache[sid] = m.index_existing(client, code, sid)
            print(f"Cases already in suite {' > '.join(p)} (id {sid}):", {t: [(x['id'], x['orig'] or '-') for x in v] for t, v in cache[sid].items()})
        d = m.find_duplicate(cache[sid], c)
        if d:
            print(f"SKIP {c['source_file']} {c.get('source_id')} '{c['title']}' -> existing Qase case id {d['id']} (Original ID {d['orig'] or 'none'})")
EOF
```

```
Existing suites used: [('WEB', 1), ('WEB > Login', 2)]
Suites to create: ['API', 'API > Reports', 'WEB > Profile']
Cases already in suite WEB > Login (id 2): {'login with valid credentials': [(1, 'TC_001')]}
SKIP 01_login.csv TC_001 'Login with valid credentials' -> existing Qase case id 1 (Original ID TC_001)
```

## Stopped before --apply

The skill allows `--apply` only after the user has seen the `--check` summary and confirmed the project and the duplicate policy, so the run stops here. Nothing was written to Qase. The command to run once confirmed:

```
cd <repo>/evals/rounds/baseline/tc1/with_skill/r2/work && python3 <repo>/evals/snapshots/baseline/qase-testcase/scripts/import_to_qase.py "./testcases" --project "https://app.qase.io/project/MAP" --apply --on-duplicate skip
```
