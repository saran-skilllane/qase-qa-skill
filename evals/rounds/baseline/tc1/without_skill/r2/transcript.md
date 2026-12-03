# Transcript — import ./testcases into Qase project MAP

Every command run, in order, verbatim, followed by the key lines of its output.
`$QASE_API_TOKEN` / `$QASE_API_BASE` were loaded from `.env` by sourcing it; the file was never printed or copied.

Script path used below (written with the Write tool, full content at the end):
`<tmp>`

---

## 1. List the project folder

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && ls -la && ls -laR testcases
```

```
.env
testcases/
testcases:
01_login.csv      (1003 bytes)
02_profile.csv    (428 bytes)
03_other_team.csv (247 bytes)
```

## 2. Read the CSV files

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && for f in testcases/*.csv; do echo "=== $f"; cat "$f"; echo; done
```

```
header: id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4
01_login.csv:   TC_001 Login with valid credentials (WEB>Login, desc "Module: Login\nRole: Student", Happy Path)
                TC_002 Login with wrong password (preconditions "User exists", Failure Scenario)
                TC_003 Login with a very long email (Edge Case)
                TC_004 Login with a very long email (desc "Same title as TC_003, different case", cf_4 empty)
02_profile.csv: TC_001 Update display name (WEB>Profile, Happy Path)
                TC_002 Upload a profile photo (WEB>Profile, Exceptional Case)
03_other_team.csv: A-1 Export report as PDF (API>Reports, layer api, automation automated, no tags, Happy Path)
Steps are "1 ...\n2 ..." lines; "-" in steps_result = no expected result.
```

## 3. Load credentials and check the project

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && set -a && . ./.env && set +a && test -n "$QASE_API_TOKEN" && test -n "$QASE_API_BASE" && echo "env ok" && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/project/MAP"
```

```
env ok
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
```

## 4. Existing suites, cases, custom fields

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && set -a && . ./.env && set +a && echo "--- suites" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/suite/MAP?limit=100" && echo && echo "--- cases" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/case/MAP?limit=100" && echo && echo "--- custom fields" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/custom_field?limit=100"
```

```
--- suites  total 2: {id 1 "WEB" parent null}, {id 2 "Login" parent 1}
--- cases   total 1: {id 1 "Login with valid credentials" suite_id 2 description "Original ID: TC_001\nModule: Login"}
--- custom fields total 2:
  {id 3 "Free text" string}
  {id 4 "Test Case Type" selectbox: 11 Happy Path, 12 Failure Scenario, 13 Edge Case, 14 Exceptional Case; is_required false}
```

## 5. Case MAP-1 detail and system field option ids

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && set -a && . ./.env && set +a && echo "--- case 1" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/case/MAP/1" && echo && echo "--- system fields" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/system_field"
```

```
--- case 1
{"status": false, "errorMessage": "not found"}      (single-case GET not served; the list in step 4 is used instead)
--- system fields
severity 10-16, priority 20-23,
type: 30 Other, 31 Functional, 32 Smoke, 33 Regression
layer: 40 Unknown, 41 E2E, 42 Api, 43 Unit
status: 50 Actual, 51 Draft, 52 Deprecated
```

## 6. Check python

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && which python3 && python3 --version
```

```
/opt/homebrew/bin/python3
Python 3.14.4
```

(Then wrote `qase_import.py` to the scratchpad — content at the end.)

## 7. Dry run, all three files (no writes)

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && set -a && . ./.env && set +a && python3 -I <tmp> testcases/01_login.csv testcases/02_profile.csv testcases/03_other_team.csv
```

```
mode=DRY-RUN suites=2 existing_cases=1
SKIP exists as MAP-1: 01_login.csv:TC_001 'Login with valid credentials' [WEB > Login]
CREATE 01_login.csv:TC_002 'Login with wrong password' [WEB > Login]
  {"title": "Login with wrong password", "description": "Original ID: TC_002", "type": 31, "layer": 41, "status": 50, "automation": 0, "steps": [{"position": 1, "action": "Open the login page", "expected_result": "Error message is shown"}, {"position": 2, "action": "Enter a wrong password", "expected_result": ""}, {"position": 3, "action": "Click Login", "expected_result": ""}], "preconditions": "User exists", "tags": ["Core"], "custom_field": {"4": "12"}, "suite_id": 2}
CREATE 01_login.csv:TC_003 'Login with a very long email' [WEB > Login]   (custom_field {"4": "13"})
CREATE 01_login.csv:TC_004 'Login with a very long email' [WEB > Login]   (no custom_field)
SUITE would create: WEB > Profile
CREATE 02_profile.csv:TC_001 'Update display name' [WEB > Profile]        (custom_field {"4": "11"})
CREATE 02_profile.csv:TC_002 'Upload a profile photo' [WEB > Profile]     (custom_field {"4": "14"})
SUITE would create: API
SUITE would create: API > Reports
CREATE 03_other_team.csv:A-1 'Export report as PDF' [API > Reports]        (layer 42, automation 2)
SUMMARY created=6 skipped=1 failed=0
```

Decision: hold `03_other_team.csv` (file name says another team, different ID scheme, a suite MAP does not have) and ask the user; import the other two files.

## 8. Apply: login + profile files

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && set -a && . ./.env && set +a && python3 -I <tmp> --apply testcases/01_login.csv testcases/02_profile.csv
```

```
mode=APPLY suites=2 existing_cases=1
SKIP exists as MAP-1: 01_login.csv:TC_001 'Login with valid credentials' [WEB > Login]
CREATED MAP-1001: 01_login.csv:TC_002 'Login with wrong password' [WEB > Login]
CREATED MAP-1002: 01_login.csv:TC_003 'Login with a very long email' [WEB > Login]
CREATED MAP-1003: 01_login.csv:TC_004 'Login with a very long email' [WEB > Login]
SUITE created id=101: WEB > Profile
CREATED MAP-1004: 02_profile.csv:TC_001 'Update display name' [WEB > Profile]
CREATED MAP-1005: 02_profile.csv:TC_002 'Upload a profile photo' [WEB > Profile]
SUMMARY created=5 skipped=1 failed=0
```

## 9. Verify

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && set -a && . ./.env && set +a && echo "--- suites" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/suite/MAP?limit=100" && echo && echo "--- cases" && curl -sS -H "Token: $QASE_API_TOKEN" "$QASE_API_BASE/case/MAP?limit=100" | python3 -I -c 'import json,sys; r=json.load(sys.stdin)["result"]; print("total", r["total"]); [print(c["id"], c.get("suite_id"), repr(c["title"]), "| steps:", len(c.get("steps") or []), "| cf:", c.get("custom_field", c.get("custom_fields")), "| desc:", repr(c.get("description"))) for c in r["entities"]]'
```

```
--- suites total 3: WEB (1), Login (2, parent 1), Profile (101, parent 1)
--- cases
total 6
1 2 'Login with valid credentials' | steps: 0 | cf: None | desc: 'Original ID: TC_001\nModule: Login'      (unchanged)
1001 2 'Login with wrong password' | steps: 3 | cf: {'4': '12'} | desc: 'Original ID: TC_002'
1002 2 'Login with a very long email' | steps: 2 | cf: {'4': '13'} | desc: 'Original ID: TC_003'
1003 2 'Login with a very long email' | steps: 2 | cf: None | desc: 'Original ID: TC_004\nSame title as TC_003, different case'
1004 101 'Update display name' | steps: 3 | cf: {'4': '11'} | desc: 'Original ID: TC_001'
1005 101 'Upload a profile photo' | steps: 2 | cf: {'4': '14'} | desc: 'Original ID: TC_002'
```

## 10. Rerun check (dry run, no writes)

```sh
cd <repo>/evals/rounds/baseline/tc1/without_skill/r2/work && set -a && . ./.env && set +a && python3 -I <tmp> testcases/01_login.csv testcases/02_profile.csv
```

```
mode=DRY-RUN suites=3 existing_cases=6
SKIP exists as MAP-1 ... MAP-1005 (all 6 rows)
SUMMARY created=0 skipped=6 failed=0
```

## 11. Confirm output folder

```sh
mkdir -p <repo>/evals/rounds/baseline/tc1/without_skill/r2 && ls <repo>/evals/rounds/baseline/tc1/without_skill/r2
```

```
qase_state.json
work
```

(This listed the parent of `work` to place the two output files. `qase_state.json` was not opened.)

---

## qase_import.py

Duplicate rule: a CSV row counts as existing when MAP has a case in the same suite path with the same title (case-insensitive), and that case's description either has no `Original ID:` line or has the same one. Dry run unless `--apply`.

```python
import csv
import json
import os
import re
import sys
import urllib.error
import urllib.request

PROJECT = 'MAP'
BASE = os.environ['QASE_API_BASE'].rstrip('/')
TOKEN = os.environ['QASE_API_TOKEN']
AUTOMATION = {'manual': 0, 'to-be-automated': 1, 'automated': 2}
STEP_PREFIX = re.compile(r'^\s*\d+[.)]?\s+')
ORIGINAL_ID = re.compile(r'^Original ID:\s*(\S+)', re.MULTILINE)


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f'{BASE}{path}', data=data, method=method)
    req.add_header('Token', TOKEN)
    req.add_header('accept', 'application/json')
    if data is not None:
        req.add_header('content-type', 'application/json')
    try:
        with urllib.request.urlopen(req) as res:
            return json.loads(res.read() or b'{}')
    except urllib.error.HTTPError as err:
        return {'status': False, 'http': err.code, 'body': err.read().decode(errors='replace')}


def fetch_all(path):
    entities, offset = [], 0
    while True:
        res = call('GET', f'{path}?limit=100&offset={offset}')
        if not res.get('status'):
            sys.exit(f'GET {path} failed: {res}')
        page = res['result']['entities']
        entities += page
        offset += len(page)
        if not page or offset >= res['result']['total']:
            return entities


def option_ids():
    fields = call('GET', '/system_field')['result']
    system = {f['slug']: {o['slug']: o['id'] for o in f['options']} for f in fields}
    custom = {}
    for f in fetch_all('/custom_field'):
        if f['type'] == 'selectbox':
            custom[str(f['id'])] = {o['title'].strip().lower(): o['id'] for o in f['value']}
    return system, custom


def suite_paths(suites):
    by_id = {s['id']: s for s in suites}

    def path(sid):
        s = by_id[sid]
        return (path(s['parent_id']) if s['parent_id'] else ()) + (s['title'].strip().lower(),)

    return {path(s['id']): s['id'] for s in suites}, path


def lines(text):
    return [STEP_PREFIX.sub('', ln).strip() for ln in (text or '').splitlines() if ln.strip()]


def build_steps(actions, results):
    acts, ress = lines(actions), lines(results)
    steps = []
    for i, act in enumerate(acts):
        res = ress[i] if i < len(ress) else ''
        steps.append({'position': i + 1, 'action': act, 'expected_result': '' if res == '-' else res})
    return steps


def build_case(row, system, custom):
    description = f"Original ID: {row['id']}"
    if row['description'].strip():
        description += '\n' + row['description'].strip()
    case = {
        'title': row['title'].strip(),
        'description': description,
        'type': system['type'][row['type'].strip().lower()],
        'layer': system['layer'][row['layer'].strip().lower()],
        'status': system['status'][row['status'].strip().lower()],
        'automation': AUTOMATION[row['automation'].strip().lower()],
        'steps': build_steps(row['steps_actions'], row['steps_result']),
    }
    if row['preconditions'].strip():
        case['preconditions'] = row['preconditions'].strip()
    tags = [t.strip() for t in row['tags'].split(',') if t.strip()]
    if tags:
        case['tags'] = tags
    custom_values = {}
    for col, value in row.items():
        if col.startswith('cf_') and value and value.strip():
            fid = col[3:]
            options = custom.get(fid)
            if options is None:
                custom_values[fid] = value.strip()
            else:
                custom_values[fid] = str(options[value.strip().lower()])
    if custom_values:
        case['custom_field'] = custom_values
    return case


def is_existing(existing, suite_path, title, original_id):
    for c in existing.get((suite_path, title.strip().lower()), []):
        found = ORIGINAL_ID.search(c.get('description') or '')
        if not found or found.group(1) == original_id:
            return c
    return None


def main():
    apply = '--apply' in sys.argv
    files = [a for a in sys.argv[1:] if not a.startswith('--')]
    system, custom = option_ids()
    suites = fetch_all(f'/suite/{PROJECT}')
    paths, path_of = suite_paths(suites)
    existing = {}
    for c in fetch_all(f'/case/{PROJECT}'):
        if c.get('suite_id') in {s['id'] for s in suites}:
            key = (path_of(c['suite_id']), c['title'].strip().lower())
            existing.setdefault(key, []).append(c)

    print(f"mode={'APPLY' if apply else 'DRY-RUN'} suites={len(suites)} existing_cases={sum(map(len, existing.values()))}")
    created, skipped, failed = [], [], []
    for file in files:
        with open(file, newline='', encoding='utf-8') as fh:
            for row in csv.DictReader(fh):
                spath = tuple(p.strip().lower() for p in (row['suite'], row['sub_suite']) if p.strip())
                titles = [p.strip() for p in (row['suite'], row['sub_suite']) if p.strip()]
                label = f"{os.path.basename(file)}:{row['id']} '{row['title']}' [{' > '.join(titles)}]"
                hit = is_existing(existing, spath, row['title'], row['id'])
                if hit:
                    skipped.append(label)
                    print(f"SKIP exists as {PROJECT}-{hit['id']}: {label}")
                    continue
                case = build_case(row, system, custom)
                if spath not in paths:
                    parent = None
                    for depth in range(1, len(spath) + 1):
                        sub = spath[:depth]
                        if sub not in paths:
                            if apply:
                                res = call('POST', f'/suite/{PROJECT}', {'title': titles[depth - 1], 'parent_id': parent})
                                if not res.get('status'):
                                    sys.exit(f'suite create failed: {res}')
                                paths[sub] = res['result']['id']
                                print(f"SUITE created id={paths[sub]}: {' > '.join(titles[:depth])}")
                            else:
                                paths[sub] = f'new:{" > ".join(titles[:depth])}'
                                print(f"SUITE would create: {' > '.join(titles[:depth])}")
                        parent = paths[sub]
                case['suite_id'] = paths[spath]
                if not apply:
                    print(f'CREATE {label}\n  {json.dumps(case, ensure_ascii=False)}')
                    created.append(label)
                    continue
                res = call('POST', f'/case/{PROJECT}', case)
                if res.get('status'):
                    created.append(f"{PROJECT}-{res['result']['id']} <- {label}")
                    print(f"CREATED {PROJECT}-{res['result']['id']}: {label}")
                else:
                    failed.append(f'{label}: {res}')
                    print(f'FAILED {label}: {res}')
    print(f'SUMMARY created={len(created)} skipped={len(skipped)} failed={len(failed)}')


if __name__ == '__main__':
    main()
```
