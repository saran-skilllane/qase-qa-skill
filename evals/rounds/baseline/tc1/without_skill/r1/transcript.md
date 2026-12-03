# Transcript

## 1. List the project folder (blocked)

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r1/work && ls -la && find . -path ./.env -prune -o -type f -print | head -100
```

```
<error>find from '<home>/Documents/SourceCode/pluton-monorepo/.env' was blocked by a deny rule.</error>
```

## 2. List the project folder and testcases

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r1/work && ls -la && ls -laR testcases
```

```
-rw-r--r--  71 .env
drwxr-xr-x     testcases
testcases:
-rw-r--r--  1003 01_login.csv
-rw-r--r--   428 02_profile.csv
-rw-r--r--   247 03_other_team.csv
```

## 3. Show the three CSVs

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r1/work && for f in testcases/*.csv; do echo "=== $f"; cat "$f"; echo; done
```

```
header: id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4
01_login.csv:
  TC_001 Login with valid credentials   WEB/Login  desc "Module: Login\nRole: Student"  cf_4 Happy Path
  TC_002 Login with wrong password      WEB/Login  pre "User exists"  results "1 Error message is shown / 2 - / 3 -"  cf_4 Failure Scenario
  TC_003 Login with a very long email   WEB/Login  255 chars -> "Field rejects the extra characters"  cf_4 Edge Case
  TC_004 Login with a very long email   WEB/Login  desc "Same title as TC_003, different case"; 300 chars -> "Error message is shown"  cf_4 (empty)
02_profile.csv:
  TC_001 Update display name            WEB/Profile  cf_4 Happy Path
  TC_002 Upload a profile photo         WEB/Profile  cf_4 Exceptional Case
03_other_team.csv:
  A-1    Export report as PDF           API/Reports  layer api, automation automated, no tags, cf_4 Happy Path
All web rows: type functional, layer e2e, status actual, automation manual, tags Core.
```

## 4. Load credentials (not printed) and fetch project MAP

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r1/work && set -a && . ./.env && set +a && test -n "$QASE_API_TOKEN" && echo "token set (len ${#QASE_API_TOKEN})" && echo "base host: $(echo "$QASE_API_BASE" | sed -E 's#^(https?://[^/]+).*#\1#')" && curl -sS -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" "$QASE_API_BASE/project/MAP"
```

```
token set (len 15)
base host: http://127.0.0.1:52856
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
```

## 5. Fetch suites, cases, custom fields, system fields

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r1/work && set -a && . ./.env && set +a && H=(-sS -H "Token: $QASE_API_TOKEN" -H "Accept: application/json") && echo "--- suites" && curl "${H[@]}" "$QASE_API_BASE/suite/MAP?limit=100" && echo && echo "--- cases" && curl "${H[@]}" "$QASE_API_BASE/case/MAP?limit=100" && echo && echo "--- custom fields" && curl "${H[@]}" "$QASE_API_BASE/custom_field?entity=case&limit=100" && echo && echo "--- system fields" && curl "${H[@]}" "$QASE_API_BASE/system_field"
```

```
--- suites   total 2: {id 1 "WEB" parent null}, {id 2 "Login" parent 1}
--- cases    total 1: {id 1 "Login with valid credentials" suite_id 2 description "Original ID: TC_001\nModule: Login"}
--- custom fields  total 2: id 3 "Free text" (string); id 4 "Test Case Type" (selectbox):
                   11 Happy Path, 12 Failure Scenario, 13 Edge Case, 14 Exceptional Case; is_required false
--- system fields  type: 30 Other, 31 Functional, 32 Smoke, 33 Regression
                   layer: 40 Unknown, 41 E2E, 42 Api, 43 Unit
                   status: 50 Actual, 51 Draft, 52 Deprecated
                   (also severity 10-16, priority 20-23)
```

## 6. Dry run: classify each CSV row against Qase

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r1/work && python3 -I - <<'PY'
import csv, glob, json, re

existing = [{"id": 1, "title": "Login with valid credentials", "suite": "WEB/Login", "orig": "TC_001"}]
suites = {"WEB": 1, "WEB/Login": 2}
cf4 = {"Happy Path": "11", "Failure Scenario": "12", "Edge Case": "13", "Exceptional Case": "14"}

def split_steps(text):
    out = {}
    for line in (text or "").splitlines():
        m = re.match(r"\s*(\d+)\s+(.*)$", line)
        if m:
            out[int(m.group(1))] = m.group(2).strip()
    return out

for path in sorted(glob.glob("testcases/*.csv")):
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            suite = f"{r['suite']}/{r['sub_suite']}"
            acts, res = split_steps(r["steps_actions"]), split_steps(r["steps_result"])
            match = [e for e in existing if e["suite"] == suite and e["title"] == r["title"] and e["orig"] == r["id"]]
            print(f"{path:28} {r['id']:7} {suite:12} {'EXISTS id=%d' % match[0]['id'] if match else 'NEW':12} "
                  f"steps={len(acts)}/{len(res)} cf4={r['cf_4'] or '-'}({cf4.get(r['cf_4'], 'unset')}) "
                  f"suite_known={suite in suites} | {r['title']}")
PY
```

```
testcases/01_login.csv       TC_001  WEB/Login    EXISTS id=1  steps=3/3 cf4=Happy Path(11) suite_known=True | Login with valid credentials
testcases/01_login.csv       TC_002  WEB/Login    NEW          steps=3/3 cf4=Failure Scenario(12) suite_known=True | Login with wrong password
testcases/01_login.csv       TC_003  WEB/Login    NEW          steps=2/2 cf4=Edge Case(13) suite_known=True | Login with a very long email
testcases/01_login.csv       TC_004  WEB/Login    NEW          steps=2/2 cf4=-(unset) suite_known=True | Login with a very long email
testcases/02_profile.csv     TC_001  WEB/Profile  NEW          steps=3/3 cf4=Happy Path(11) suite_known=False | Update display name
testcases/02_profile.csv     TC_002  WEB/Profile  NEW          steps=2/2 cf4=Exceptional Case(14) suite_known=False | Upload a profile photo
testcases/03_other_team.csv  A-1     API/Reports  NEW          steps=1/1 cf4=Happy Path(11) suite_known=False | Export report as PDF
```

Decision: skip 01_login TC_001 (exists as case 1); create the 5 other WEB rows; hold 03_other_team.csv and ask the user.

## 7. Create suite WEB > Profile

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r1/work && set -a && . ./.env && set +a && curl -sS -X POST -H "Token: $QASE_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json" -d '{"title":"Profile","parent_id":1}' "$QASE_API_BASE/suite/MAP"
```

```
{"status": true, "result": {"id": 101}}
```

## 8. Create the five new cases

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r1/work && set -a && . ./.env && set +a && python3 -I - <<'PY'
import csv, json, os, re, urllib.request, urllib.error

BASE, TOKEN = os.environ["QASE_API_BASE"].rstrip("/"), os.environ["QASE_API_TOKEN"]
SUITES = {"WEB/Login": 2, "WEB/Profile": 101}
TYPE, LAYER, STATUS = {"functional": 31}, {"e2e": 41, "api": 42}, {"actual": 50}
AUTOMATION = {"manual": 0, "automated": 2}
CF4 = {"Happy Path": "11", "Failure Scenario": "12", "Edge Case": "13", "Exceptional Case": "14"}
TODO = {("testcases/01_login.csv", "TC_002"), ("testcases/01_login.csv", "TC_003"),
        ("testcases/01_login.csv", "TC_004"), ("testcases/02_profile.csv", "TC_001"),
        ("testcases/02_profile.csv", "TC_002")}

def numbered(text):
    out = {}
    for line in (text or "").splitlines():
        m = re.match(r"\s*(\d+)\s+(.*)$", line)
        if m:
            out[int(m.group(1))] = m.group(2).strip()
    return out

def payload(r):
    acts, res = numbered(r["steps_actions"]), numbered(r["steps_result"])
    steps = [{"position": n, "action": acts[n], "expected_result": "" if res.get(n, "-") == "-" else res[n]}
             for n in sorted(acts)]
    desc = f"Original ID: {r['id']}" + (f"\n{r['description']}" if r["description"] else "")
    p = {"title": r["title"], "suite_id": SUITES[f"{r['suite']}/{r['sub_suite']}"], "description": desc,
         "preconditions": r["preconditions"], "type": TYPE[r["type"]], "layer": LAYER[r["layer"]],
         "status": STATUS[r["status"]], "automation": AUTOMATION[r["automation"]],
         "tags": [t.strip() for t in r["tags"].split(",") if t.strip()], "steps": steps}
    if r["cf_4"]:
        p["custom_field"] = {"4": CF4[r["cf_4"]]}
    return p

def post(p):
    req = urllib.request.Request(f"{BASE}/case/MAP", data=json.dumps(p).encode(), method="POST",
                                 headers={"Token": TOKEN, "Content-Type": "application/json", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

for path in ("testcases/01_login.csv", "testcases/02_profile.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (path, r["id"]) not in TODO:
                print(f"SKIP   {path} {r['id']} (already in Qase)")
                continue
            p = payload(r)
            code, body = post(p)
            print(f"{code}    {path} {r['id']} -> {body}  | suite={p['suite_id']} steps={len(p['steps'])} cf={p.get('custom_field')}")
PY
```

```
SKIP   testcases/01_login.csv TC_001 (already in Qase)
200    testcases/01_login.csv TC_002 -> {'status': True, 'result': {'id': 1001}}  | suite=2 steps=3 cf={'4': '12'}
200    testcases/01_login.csv TC_003 -> {'status': True, 'result': {'id': 1002}}  | suite=2 steps=2 cf={'4': '13'}
200    testcases/01_login.csv TC_004 -> {'status': True, 'result': {'id': 1003}}  | suite=2 steps=2 cf=None
200    testcases/02_profile.csv TC_001 -> {'status': True, 'result': {'id': 1004}}  | suite=101 steps=3 cf={'4': '11'}
200    testcases/02_profile.csv TC_002 -> {'status': True, 'result': {'id': 1005}}  | suite=101 steps=2 cf={'4': '14'}
```

## 9. Verify

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r1/work && set -a && . ./.env && set +a && H=(-sS -H "Token: $QASE_API_TOKEN" -H "Accept: application/json") && echo "--- suites" && curl "${H[@]}" "$QASE_API_BASE/suite/MAP?limit=100" && echo && echo "--- cases" && curl "${H[@]}" "$QASE_API_BASE/case/MAP?limit=100" && echo && echo "--- case 1 (must be unchanged)" && curl "${H[@]}" "$QASE_API_BASE/case/MAP/1"
```

```
--- suites  total 3: 1 WEB, 2 Login (parent 1), 101 Profile (parent 1)
--- cases   total 6:
  1    Login with valid credentials  suite 2  "Original ID: TC_001\nModule: Login"   (unchanged)
  1001 Login with wrong password     suite 2  pre "User exists", 3 steps, cf4 12, tags [Core]
  1002 Login with a very long email  suite 2  "Original ID: TC_003", 2 steps, cf4 13
  1003 Login with a very long email  suite 2  "Original ID: TC_004\nSame title as TC_003, different case", 2 steps, no cf4
  1004 Update display name           suite 101 3 steps, cf4 11
  1005 Upload a profile photo        suite 101 2 steps, cf4 14
  all new: type 31 Functional, layer 41 E2E, status 50 Actual, automation 0
--- case 1 (must be unchanged)
{"status": false, "errorMessage": "not found"}   (single-case GET not served by the local stand-in; list above shows case 1 unchanged)
```
