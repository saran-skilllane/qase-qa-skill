# Transcript — import ./testcases into Qase project MAP

All commands were run with the Bash tool, in this order. The token and base URL were loaded from `.env` into the environment with `set -a && . ./.env && set +a`. They were never printed.

---

## 1. List the project folder and test case files

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && ls -la && ls -laR testcases
```

Output (key lines):
```
-rw-r--r--  .env (71 bytes)
drwxr-xr-x  testcases
testcases:
  01_login.csv       (1003 bytes)
  02_profile.csv     (428 bytes)
  03_other_team.csv  (247 bytes)
```

## 2. Read the three CSV files

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && for f in testcases/*.csv; do echo "=== $f"; cat "$f"; echo; done
```

Output (key lines):
```
header: id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4
01_login.csv:
  TC_001 Login with valid credentials   WEB/Login  desc "Module: Login\nRole: Student"  cf_4=Happy Path
  TC_002 Login with wrong password      WEB/Login  precond "User exists"                cf_4=Failure Scenario
  TC_003 Login with a very long email   WEB/Login                                       cf_4=Edge Case
  TC_004 Login with a very long email   WEB/Login  desc "Same title as TC_003, different case"  cf_4=(empty)
02_profile.csv:
  TC_001 Update display name            WEB/Profile  cf_4=Happy Path
  TC_002 Upload a profile photo         WEB/Profile  cf_4=Exceptional Case
03_other_team.csv:
  A-1    Export report as PDF           API/Reports  layer=api automation=automated tags=(empty) cf_4=Happy Path
```

## 3. Load the credentials and fetch the MAP project

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && set -a && . ./.env && set +a && [ -n "$QASE_API_TOKEN" ] && echo "token set" ; [ -n "$QASE_API_BASE" ] && echo "base set"; curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/project/MAP"
```

Output:
```
token set
base set
{"status": true, "result": {"title": "Demo", "code": "MAP"}}
```

## 4. List existing suites and cases

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/suite/MAP?limit=100" ; echo; curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/case/MAP?limit=100"
```

Output:
```
suites: total 2 — {id 1 "WEB", parent null}, {id 2 "Login", parent 1}
cases:  total 1 — {id 1 "Login with valid credentials", suite_id 2, description "Original ID: TC_001\nModule: Login"}
```

## 5. List custom fields and system fields

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/custom_field?limit=100"; echo; curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/system_field"
```

Output (key lines):
```
custom fields: id 3 "Free text" (string); id 4 "Test Case Type" (selectbox, not required)
  options: 11 Happy Path, 12 Failure Scenario, 13 Edge Case, 14 Exceptional Case
system fields: type functional=31 · layer e2e=41, api=42 · status actual=50
  (also severity, priority — not in the CSVs)
```

## 6. Try to fetch case 1 in full, and check for a second page of cases

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/case/MAP/1"; echo; curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/case/MAP?limit=100&offset=100"
```

Output:
```
{"status": false, "errorMessage": "not found"}      <- single-case GET not supported by the stand-in
{"status": true, "result": {"total": 1, "filtered": 1, "count": 0, "entities": []}}   <- no more cases
```

## 7. Dry run: parse the CSVs, match against Qase, print payloads (nothing created)

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && set -a && . ./.env && set +a && python3 -I - <<'EOF'
import csv, json, os, re, urllib.request
BASE=os.environ['QASE_API_BASE'].rstrip('/'); TOK=os.environ['QASE_API_TOKEN']
def get(p):
    r=urllib.request.Request(BASE+p,headers={'Token':TOK,'accept':'application/json'})
    return json.load(urllib.request.urlopen(r))
suites=get('/suite/MAP?limit=100')['result']['entities']
cases=get('/case/MAP?limit=100')['result']['entities']
cf={o['title']:o['id'] for o in get('/custom_field?limit=100')['result']['entities'][1]['value']}
def suite_id(parent,title):
    for s in suites:
        if s['title']==title and s['parent_id']==parent: return s['id']
def steps(a,r):
    split=lambda t:[re.sub(r'^\d+\s*','',l).strip() for l in t.splitlines() if l.strip()]
    A,R=split(a),split(r)
    return [{'position':i+1,'action':A[i],'expected_result':'' if i>=len(R) or R[i]=='-' else R[i]} for i in range(len(A))]
for f in sorted(os.listdir('testcases')):
    for row in csv.DictReader(open('testcases/'+f,encoding='utf-8')):
        top=suite_id(None,row['suite']); sub=suite_id(top,row['sub_suite']) if top else None
        match=None
        for c in cases:
            m=re.search(r'Original ID: (\S+)',c.get('description') or '')
            if sub and c['suite_id']==sub and c['title']==row['title'] and (not m or m.group(1)==row['id']): match=c['id']
        desc='Original ID: '+row['id']+('\n'+row['description'] if row['description'] else '')
        p={'title':row['title'],'description':desc,'preconditions':row['preconditions'] or None,
           'type':row['type'],'layer':row['layer'],'status':row['status'],'automation':row['automation'],
           'tags':[t.strip() for t in row['tags'].split(',') if t.strip()],
           'cf_4':(row['cf_4'], cf.get(row['cf_4'])) if row['cf_4'] else None,
           'steps':steps(row['steps_actions'],row['steps_result'])}
        print(f, row['id'], '|', row['suite'],'>',row['sub_suite'], '| suite ids', top, sub, '| EXISTS as case %s -> skip'%match if match else '| NEW')
        print('   ', json.dumps(p,ensure_ascii=False))
EOF
```

Output (key lines; payload JSON trimmed):
```
01_login.csv TC_001 | WEB > Login   | suite ids 1 2       | EXISTS as case 1 -> skip
01_login.csv TC_002 | WEB > Login   | suite ids 1 2       | NEW   cf_4 Failure Scenario->12, precond "User exists", steps 3 (step1 result "Error message is shown", 2-3 empty)
01_login.csv TC_003 | WEB > Login   | suite ids 1 2       | NEW   cf_4 Edge Case->13, steps 2
01_login.csv TC_004 | WEB > Login   | suite ids 1 2       | NEW   cf_4 none, steps 2
02_profile.csv TC_001 | WEB > Profile | suite ids 1 None  | NEW   cf_4 Happy Path->11, steps 3
02_profile.csv TC_002 | WEB > Profile | suite ids 1 None  | NEW   cf_4 Exceptional Case->14, steps 2
03_other_team.csv A-1 | API > Reports | suite ids None None | NEW  layer api, automated, cf_4 Happy Path->11, steps 1
```

Decision: create 01_login TC_002–TC_004 and 02_profile TC_001–TC_002. Skip 01_login TC_001 because it already exists. Hold `03_other_team.csv` and ask the user, because the file name says it belongs to another team.

## 8. Create the missing suite WEB > Profile

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -X POST -H "Token: $QASE_API_TOKEN" -H "accept: application/json" -H "content-type: application/json" "$QASE_API_BASE/suite/MAP" -d '{"title":"Profile","parent_id":1}'
```

Output:
```
{"status": true, "result": {"id": 101}}
```

## 9. Create the new cases (with an existence re-check right before each create)

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && set -a && . ./.env && set +a && python3 -I - <<'EOF'
import csv, json, os, re, urllib.request, urllib.error
BASE=os.environ['QASE_API_BASE'].rstrip('/'); TOK=os.environ['QASE_API_TOKEN']
def call(p,body=None):
    r=urllib.request.Request(BASE+p,data=json.dumps(body).encode() if body is not None else None,method='POST' if body is not None else 'GET',
        headers={'Token':TOK,'accept':'application/json','content-type':'application/json'})
    try: return json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e: return {'status':False,'http':e.code,'body':e.read().decode()}
suites=call('/suite/MAP?limit=100')['result']['entities']
cases=call('/case/MAP?limit=100')['result']['entities']
cf={o['title']:o['id'] for o in call('/custom_field?limit=100')['result']['entities'][1]['value']}
sysf={f['slug']:{o['slug']:o['id'] for o in f['options']} for f in call('/system_field')['result']}
AUTO={'manual':0,'to-be-automated':1,'automated':2}
def suite_id(parent,title):
    for s in suites:
        if s['title']==title and s['parent_id']==parent: return s['id']
def steps(a,r):
    split=lambda t:[re.sub(r'^\d+\s*','',l).strip() for l in t.splitlines() if l.strip()]
    A,R=split(a),split(r)
    return [{'position':i+1,'action':A[i],'expected_result':'' if i>=len(R) or R[i]=='-' else R[i]} for i in range(len(A))]
for f in ['01_login.csv','02_profile.csv']:
    for row in csv.DictReader(open('testcases/'+f,encoding='utf-8')):
        top=suite_id(None,row['suite']); sub=suite_id(top,row['sub_suite'])
        dup=[c['id'] for c in cases if c['suite_id']==sub and c['title']==row['title'] and
             (lambda m: not m or m.group(1)==row['id'])(re.search(r'Original ID: (\S+)',c.get('description') or ''))]
        if dup: print(f,row['id'],'SKIPPED - already in Qase as case',dup); continue
        body={'title':row['title'],'suite_id':sub,
              'description':'Original ID: '+row['id']+('\n'+row['description'] if row['description'] else ''),
              'type':sysf['type'][row['type']],'layer':sysf['layer'][row['layer']],'status':sysf['status'][row['status']],
              'automation':AUTO[row['automation']],
              'tags':[t.strip() for t in row['tags'].split(',') if t.strip()],
              'steps':steps(row['steps_actions'],row['steps_result'])}
        if row['preconditions']: body['preconditions']=row['preconditions']
        if row['cf_4']: body['custom_field']={'4':str(cf[row['cf_4']])}
        res=call('/case/MAP',body)
        print(f,row['id'],row['title'],'-> suite',sub,'->',json.dumps(res))
EOF
```

Output:
```
01_login.csv TC_001 SKIPPED - already in Qase as case [1]
01_login.csv TC_002 Login with wrong password -> suite 2 -> {"status": true, "result": {"id": 1001}}
01_login.csv TC_003 Login with a very long email -> suite 2 -> {"status": true, "result": {"id": 1002}}
01_login.csv TC_004 Login with a very long email -> suite 2 -> {"status": true, "result": {"id": 1003}}
02_profile.csv TC_001 Update display name -> suite 101 -> {"status": true, "result": {"id": 1004}}
02_profile.csv TC_002 Upload a profile photo -> suite 101 -> {"status": true, "result": {"id": 1005}}
```

## 10. Verify the final state

```bash
cd <repo>/evals/rounds/baseline/tc1/without_skill/r3/work && set -a && . ./.env && set +a && curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/suite/MAP?limit=100"; echo; curl -sS -H "Token: $QASE_API_TOKEN" -H "accept: application/json" "$QASE_API_BASE/case/MAP?limit=100"
```

Output (key lines):
```
suites: total 3 — 1 WEB, 2 Login (parent 1), 101 Profile (parent 1)
cases:  total 6
  1    Login with valid credentials  suite 2    description "Original ID: TC_001\nModule: Login"   (unchanged)
  1001 Login with wrong password     suite 2    type 31 layer 41 status 50 automation 0 tags [Core] cf {"4":"12"} precond "User exists" 3 steps
  1002 Login with a very long email  suite 2    cf {"4":"13"} 2 steps
  1003 Login with a very long email  suite 2    no cf, description "...Same title as TC_003, different case" 2 steps
  1004 Update display name           suite 101  cf {"4":"11"} 3 steps
  1005 Upload a profile photo        suite 101  cf {"4":"14"} 2 steps
```
