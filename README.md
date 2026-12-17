# qase-qa-skill

ชุด **Claude skill 2 ตัว** สำหรับงาน QA บน [Qase.io](https://app.qase.io) (app.qase.io) ที่ช่วยให้ทีมย้าย test case จาก Google Sheet / Excel เข้า Qase แล้วสร้าง test run พร้อมผลทดสอบได้ โดยทุกขั้นเขียนผ่าน Qase REST API ด้วยสคริปต์ที่ผ่านการทดสอบแล้ว ไม่ได้ให้ Claude เขียนคำสั่ง API เอง

| Skill | ทำอะไร |
|---|---|
| [`qase-testcase`](qase-testcase/SKILL.md) | แปลง Sheet/Excel/CSV เป็นรูปแบบของ Qase, import ทั้งโฟลเดอร์หรือไฟล์เดียวเข้า project (suite / sub suite, custom field `cf_N`, เลือกแทนที่หรือข้ามเคสซ้ำ) และใส่ Qase case id (`MAP-123`) กลับลงชีตผลทดสอบ |
| [`qase-create-test-run`](qase-create-test-run/SKILL.md) | สร้าง test run จากชีตผลทดสอบ แล้วส่งผลทีละเคส (passed / failed / skipped) พร้อมลิงก์ผลใน comment |

ทั้งสองตัวใช้ Python standard library ล้วน (Python 3.8 ขึ้นไป) และเรียกใช้เองจาก terminal โดยไม่ผ่าน Claude ก็ได้

## ภาพรวมการทำงาน

```mermaid
flowchart LR
    A[Google Sheet / Excel<br/>test case] -->|convert_to_qase.py| B[Qase CSV / JSON]
    B -->|import_to_qase.py| C[(Qase project<br/>suite + test case)]
    C -->|map_sheet_ids_to_qase.py| D[ชีตผลทดสอบ<br/>TC ID = MAP-123]
    D -->|create_test_run.py| E[Qase test run<br/>+ ผลทีละเคส]
    subgraph qase-testcase
      A
      B
      C
      D
    end
    subgraph qase-create-test-run
      E
    end
```

ทุกคำสั่งที่เขียนลง Qase ถูกออกแบบเป็น 3 ขั้นเสมอ: **dry-run** (ออฟไลน์ ไม่ใช้ token) → **`--check`** (เรียก API แบบอ่านอย่างเดียว) → **`--apply`** (เขียนจริง) และ skill จะไม่ไป `--apply` ก่อนที่คุณจะเห็นผล `--check` และยืนยันแล้ว

---

## สิ่งที่ต้องมี

- Python 3.8 ขึ้นไป (`python3 --version`) เปิด terminal ได้ (macOS / Linux / Windows)
- **Qase API token** ที่มีสิทธิ์สร้าง suite, test case และ test run ใน project ที่จะใช้ (token role อ่านอย่างเดียวจะได้ `403`) สร้างได้ที่ Qase: รูปโปรไฟล์ → *API tokens*
- `openpyxl` เฉพาะกรณีต้องแปลงไฟล์ `.xlsx` (`pip install -r requirements.txt`) การ import CSV และการสร้าง test run ไม่ต้องติดตั้งอะไรเพิ่ม

## โครงสร้าง repo

```
qase-testcase/                skill ที่ 1 (SKILL.md + scripts + references)
  scripts/
    convert_to_qase.py        Sheet/Excel/CSV -> qase-cases.json + qase-import.csv
    import_to_qase.py         โฟลเดอร์/ไฟล์ CSV หรือ JSON -> Qase API
    map_sheet_ids_to_qase.py  ใส่ Qase case id ลงคอลัมน์ TC ID ของชีตผลทดสอบ (อ่านอย่างเดียว)
    qase_api.py               client บางๆ + retry / rate limit
    qase_common.py            alias ของคอลัมน์, parse step, enum
  references/                 เอกสารที่ Claude เปิดอ่านเมื่อจำเป็น
qase-create-test-run/         skill ที่ 2
  scripts/create_test_run.py
  scripts/qase_api.py         สำเนาเดียวกับของ skill 1 (ให้แต่ละ skill ใช้งานได้เดี่ยวๆ; เทสต์ตรวจว่าเหมือนกัน)
  references/
examples/                     ไฟล์ตัวอย่าง (xlsx, mapping.json, flat_cases/*.csv, result_sheet.example.csv)
tools/
  install_claude_code.sh      ติดตั้งทั้งสอง skill ให้ Claude Code
  build_skill_zips.py         สร้าง zip ต่อ skill สำหรับอัปโหลดใน Claude Desktop
tests/                        pytest + Qase จำลองในเครื่อง (ไม่ต้องใช้ token จริง)
.env.example                  แม่แบบไฟล์ตั้งค่า token
```

---

## ติดตั้ง

ขั้นแรกเหมือนกันทุกแบบ คือ clone repo

```bash
git clone https://github.com/saran-skilllane/qase-qa-skill.git
cd qase-qa-skill
```

### A) Claude Code

Claude Code อ่าน skill จากโฟลเดอร์ `~/.claude/skills/<ชื่อ-skill>/SKILL.md` (ใช้ได้ทุก project) หรือ `.claude/skills/<ชื่อ-skill>/SKILL.md` ในโฟลเดอร์ project (ใช้เฉพาะ project นั้นและ commit แชร์ให้ทีมได้) ใช้สคริปต์ที่เตรียมไว้ให้ซึ่งคัดลอกทั้งสอง skill เข้าไปให้:

```bash
tools/install_claude_code.sh
```

ตัวเลือกอื่นๆ ของสคริปต์เดียวกัน:

```bash
tools/install_claude_code.sh --link
tools/install_claude_code.sh --project
```

`--link` สร้าง symlink ชี้กลับมาที่ repo นี้ ทำให้ `git pull` แล้ว skill อัปเดตตามทันที ส่วน `--project` ติดตั้งลง `./.claude/skills` ของโฟลเดอร์ที่คุณยืนอยู่ ถ้ามี skill ชื่อเดียวกันอยู่แล้วสคริปต์จะไม่ทับ ต้องลบของเดิมก่อนติดตั้งใหม่

ถ้าไม่อยากใช้สคริปต์ ทำเองได้ด้วยคำสั่งเดียว:

```bash
mkdir -p ~/.claude/skills && cp -R qase-testcase qase-create-test-run ~/.claude/skills/
```

**ตรวจว่าติดตั้งแล้ว:** เปิด Claude Code แล้วพิมพ์ `/skills` ควรเห็น `qase-testcase` และ `qase-create-test-run` ถ้าโฟลเดอร์ `~/.claude/skills` เพิ่งถูกสร้างหลังเปิด session ให้พิมพ์ `/reload-skills` (ครั้งต่อไป Claude Code จะตรวจการเปลี่ยนแปลงเองโดยไม่ต้อง restart)

**ตั้งค่า token:** สคริปต์อ่าน `QASE_API_TOKEN` จาก environment ก่อน แล้วจึงอ่านไฟล์ `.env` ใน **โฟลเดอร์ที่รันคำสั่ง** (ปกติคือโฟลเดอร์ที่คุณเปิด `claude`) วิธีที่แนะนำคือสร้าง `.env` ในโฟลเดอร์งานของคุณ:

```bash
cp /path/to/qase-qa-skill/.env.example .env
```

แล้วแก้ `QASE_API_TOKEN=` ในไฟล์ (ดูรายละเอียดทุกตัวแปรใน [`.env.example`](.env.example)) และตรวจให้แน่ใจว่าโฟลเดอร์งานนั้นมี `.env` อยู่ใน `.gitignore` ถ้าเป็น git repo ทางเลือกคือ `export QASE_API_TOKEN=...` ใน terminal ก่อนพิมพ์ `claude` หรือชี้ไฟล์ด้วย `--env-file /path/to/.env`

### B) Claude Desktop (และ claude.ai)

Claude Desktop รับ skill เป็นไฟล์ zip ที่มีโฟลเดอร์ skill อยู่ที่ราก และชื่อโฟลเดอร์ต้องตรงกับ `name` ใน `SKILL.md` สคริปต์ด้านล่างสร้างให้ถูกรูปแบบ (ไม่ใส่ `.env` และไฟล์ cache ลงใน zip):

```bash
python3 tools/build_skill_zips.py
```

ได้ไฟล์ `dist/qase-testcase.zip` และ `dist/qase-create-test-run.zip` จากนั้น:

1. เปิด **Settings → Capabilities** และเปิด *Code execution and file creation* (ถ้าไม่เปิด จะไม่เห็นส่วน Skills) บนแผน Team / Enterprise ต้องให้ Owner เปิดที่ Admin settings → Capabilities ก่อน
2. เลื่อนไปที่ส่วน **Skills** กด **Upload skill** แล้วอัปโหลด zip ทีละไฟล์ (รวม 2 ครั้ง)
3. ตรวจว่าทั้งสอง skill อยู่ในรายการและเปิดใช้งานอยู่ แล้วเริ่มแชทใหม่พิมพ์ว่า "import test case เข้า Qase" ควรเห็น Claude ถามคำถาม Step 0 ทั้ง 3 ข้อ

Skill ที่อัปโหลดเป็นของบัญชีคุณเท่านั้น ถ้าจะแจกให้เพื่อนร่วมทีมที่ไม่ใช้ git ให้แนบ zip ไว้ใน GitHub Releases ของ repo นี้ หรือให้ Owner ของ Team / Enterprise ติดตั้งให้ทั้ง organization

> **ข้อควรระวังสำคัญสำหรับ Claude Desktop** Claude รันสคริปต์ใน sandbox ของตัวเอง ซึ่งไม่เห็นไฟล์ `.env` บนเครื่องคุณ และในการทดสอบของเรา sandbox ติดต่อ `api.qase.io` ไม่ได้ (proxy ตอบ `403`) หาก workspace ของคุณไม่ได้อนุญาตโดเมนนี้ ดังนั้นแนวทางที่ใช้ได้แน่นอนคือแบ่งงานกัน: ให้ Claude ถาม Step 0, ตรวจไฟล์ด้วย dry-run (ออฟไลน์ ใช้ได้ใน sandbox) แล้วให้ **คุณรัน `--check` และ `--apply` เองใน terminal** ด้วยคำสั่งที่ Claude เตรียมให้ (ผลเหมือนกันเพราะเป็นสคริปต์ตัวเดียวกัน ดูหัวข้อ C) ต่อให้ผู้ดูแลระบบอนุญาตโดเมน `api.qase.io` แล้ว ก็ยังไม่มีช่องทางที่ปลอดภัยในการส่ง token เข้า sandbox (ห้ามวางในแชท) จึงแนะนำให้รัน `--check` / `--apply` ใน terminal เสมอ

### C) ใช้สคริปต์ตรงๆ โดยไม่ผ่าน Claude

ไม่ต้องติดตั้งอะไร รันจาก repo ได้เลย (ตัวอย่างในหัวข้อ "วิธีใช้" ด้านล่างเป็นคำสั่งแบบนี้ทั้งหมด) แนะนำให้ใช้วิธีนี้สำหรับขั้น `--check` / `--apply` เสมอ ถ้าคุณใช้ Claude Desktop

```bash
cp .env.example .env
```

แก้ `.env` ใส่ token แล้วรันคำสั่งจากโฟลเดอร์ที่มี `.env` นั้น

---

## วิธีใช้ skill ที่ 1: `qase-testcase`

### พูดกับ Claude

พิมพ์เป็นภาษาไทยหรืออังกฤษก็ได้ เช่น

> "import test case ในโฟลเดอร์นี้เข้า Qase"
> "แปลง Google Sheet test case เป็นรูปแบบ Qase แล้วนำเข้า project MAP"

Claude จะถาม 3 ข้อนี้ก่อนทำอะไร (ตอบทีเดียวทั้ง 3 บรรทัดได้):

```
Test cases path: /Users/me/testcases
Project path: https://app.qase.io/project/MAP
Is replace new value from existing test: No
```

| คำถาม | ความหมาย | ส่งให้สคริปต์ผ่าน |
|---|---|---|
| Test cases path | โฟลเดอร์ (import ทุก `.csv` / `.json` เรียงตามชื่อไฟล์) หรือไฟล์เดียว | argument แรก |
| Project path | URL ของ project หรือแค่ code เช่น `MAP` | `--project` |
| Is replace new value from existing test | **No** = เคสที่มีอยู่แล้วคงค่าเดิมและข้าม, **Yes** = แทนที่เคสเดิมด้วยค่าใหม่ | `--on-duplicate skip` (No) / `--on-duplicate replace` (Yes) |

เคสที่ถือว่า "ซ้ำ" คือ title เดียวกัน (ไม่สนตัวพิมพ์ใหญ่เล็กและช่องว่างเกิน) ใน suite เดียวกัน และถ้า CSV มีคอลัมน์ `id` ก็ต้องตรงกับบรรทัด `Original ID: <id>` ที่สคริปต์ใส่ไว้ต้น description ตอน import ครั้งก่อน เมื่อเลือก Yes จะแทนที่เฉพาะ field ที่มีค่าในไฟล์ เซลล์ว่างไม่ลบข้อมูลเดิม

### รูปแบบ CSV ที่ import ได้ทันที

```
id,title,suite,sub_suite,description,preconditions,type,layer,status,automation,tags,steps_actions,steps_result,cf_4
```

ดูไฟล์จริงที่ [`examples/flat_cases/01_login.csv`](examples/flat_cases/01_login.csv) จุดที่ต้องรู้:

- `suite` และ `sub_suite` กลายเป็นโฟลเดอร์และโฟลเดอร์ย่อยใน Qase ถ้ามีโฟลเดอร์ชื่อเดียวกันอยู่แล้วจะใช้ตัวเดิม ไม่สร้างซ้ำ
- `steps_actions` กับ `steps_result` เขียนทีละบรรทัดในเซลล์เดียว ขึ้นต้นด้วยเลขลำดับ (`1 Open the login page`) ถ้า step ไหนไม่มีผลที่คาดหวังให้ใส่ `-`
- `cf_4` คือ custom field ที่มี id = 4 (เช่น TEST CASE TYPE) ค่าในเซลล์เป็น **ชื่อ option** (`Happy Path`, `Failure Scenario`, `Edge Case`, `Exceptional Case`) สคริปต์อ่านรายการ option ของ project ที่เลือกแล้วแปลงเป็น option id ให้เอง จึงใช้ CSV ชุดเดียวกับหลาย project ได้ ถ้าชื่อไม่ตรงจะหยุดก่อนเขียนอะไรและแจ้งรายการที่ใช้ได้ ถ้า project อื่นใช้เลข id ของ field ต่างจาก 4 ให้เปลี่ยนชื่อหัวคอลัมน์ให้ตรง เช่น `cf_7`
- title ที่ยาวเกิน 255 ตัวอักษร (ข้อจำกัดของ Qase) จะถูกตัดและต่อท้ายด้วย `…` ส่วน title เต็มเก็บไว้ที่บรรทัด `Full title:` บนสุดของ description

### ถ้าข้อมูลยังเป็น Google Sheet หรือ Excel

```bash
pip install -r requirements.txt
python3 qase-testcase/scripts/convert_to_qase.py examples/sample_testcases.xlsx --out-dir out
```

ตัวแปลงจับชื่อหัวคอลัมน์ทั้งอังกฤษและไทย (`Test Case`, `Test Steps`, `Expected Result`, `Module`, `Priority`, `ขั้นตอน`, `ผลที่คาดหวัง`) ผลลัพธ์คือ `out/qase-cases.json`, `out/qase-import.csv` และ `out/conversion-report.json` ถ้าหัวคอลัมน์ไม่ตรงให้ทำ `mapping.json` ตาม [`examples/mapping.example.json`](examples/mapping.example.json) และ [`references/column-mapping.md`](qase-testcase/references/column-mapping.md) ถ้าข้อมูลอยู่ใน Google Sheet ให้ Claude อ่านผ่าน Google Sheets connector แล้วเขียนเป็น CSV ให้ หรือดาวน์โหลดแท็บนั้นเป็น CSV (UTF-8) เอง

### ขั้นตอนมาตรฐาน: dry-run → check → apply

**1) dry-run** (ออฟไลน์ ไม่ใช้ token) ดูว่าแต่ละไฟล์จะไปอยู่ suite ไหน กี่เคส:

```bash
python3 qase-testcase/scripts/import_to_qase.py examples/flat_cases --project https://app.qase.io/project/DEMO
```

```
[DRY-RUN] 3 file(s), 7 cases; suites: 0 existing, 5 to create; on duplicate: skip.
Duplicates are looked up in Qase with --check or --apply (this dry-run is offline).
  01_login.csv         -> WEB > Login      4 cases
  02_profile.csv       -> WEB > Profile    2 cases
  03_other_team.csv    -> API > Reports    1 cases
...
Nothing was written to Qase. Re-run with --apply to import.
```

**2) check** (อ่านอย่างเดียว ต้องใช้ token) แสดงชื่อ project, จำนวน suite ที่มีอยู่/ที่จะสร้าง, เคสที่จะสร้าง/แทนที่/ข้าม และตรวจ label ของ `cf_N` กับ option ของ project จริง:

```bash
python3 qase-testcase/scripts/import_to_qase.py /path/to/testcases --project MAP --check --on-duplicate skip
```

**3) apply** (เขียนจริง) ทำเมื่อเห็นชื่อ project และตัวเลขใน `--check` ถูกต้องแล้วเท่านั้น:

```bash
python3 qase-testcase/scripts/import_to_qase.py /path/to/testcases --project MAP --apply --on-duplicate skip
python3 qase-testcase/scripts/import_to_qase.py /path/to/testcases --project MAP --apply --on-duplicate replace
```

`--apply` ตรวจไฟล์ทั้งหมดก่อน (ถ้าไฟล์ใดผิด จะไม่เขียนอะไรเลย), สร้าง suite ที่ยังไม่มี, ส่งเคสเป็น batch, ลองใหม่เมื่อโดน `429` ตาม `Retry-After` (คำขออ่านลองใหม่เมื่อโดน `5xx` ด้วย แต่ POST ที่โดน `5xx` จะไม่ส่งซ้ำ เพราะ Qase อาจบันทึกไปแล้ว), แยก batch เมื่อโดน `413`, และหยุดเองเมื่อ 10 เคสแรกล้มเหลวพร้อมแสดงเหตุผลจาก Qase ผลสรุปเขียนที่ `out/import-report.json`

**ข้อแนะนำ:** import ครั้งแรกเข้า project จริง ให้ลอง 1 ไฟล์ใน project ทดสอบก่อนด้วย `--only <ส่วนของชื่อไฟล์>` เพราะ Qase ปฏิเสธค่าบางอย่างได้แม้ dry-run ผ่าน

### ใส่ Qase case id ลงชีตผลทดสอบ (เตรียมก่อนสร้าง test run)

ชีตผลทดสอบมักใช้ id ของผู้เขียนเอง (`001`, `TC_013`) ซึ่งซ้ำกันข้ามไฟล์ สคริปต์นี้ไปหาเคสใน Qase (อ่านอย่างเดียว) แล้วใส่ id จริงของ Qase ลงคอลัมน์ `TC ID` โดยจับคู่ใน suite ที่ระบุในคอลัมน์ `Qase suite` ด้วย title เป็นหลัก

```bash
python3 qase-testcase/scripts/map_sheet_ids_to_qase.py results.csv --project MAP
python3 qase-testcase/scripts/map_sheet_ids_to_qase.py results.csv --project MAP --write
```

คำสั่งแรกเป็น dry-run แสดงผลสรุปและรายการ "Rows to look at" ที่จับคู่ไม่ได้หรือไม่แน่ใจ ตรวจรายการนี้ก่อนรันคำสั่งที่สองที่ใช้ `--write` ซึ่งจะสำรองไฟล์เดิมเป็น `results.backup_before_qase_id.csv`, เขียนทับเฉพาะคอลัมน์ `TC ID` และสร้างรายงาน `results.qase_id_report.csv` (ไม่ทับ backup เดิมถ้ามีอยู่แล้ว) แถวที่จับคู่ไม่ได้จะคงค่าเดิมไว้ และจะถูกตัดออกจาก test run ในขั้นถัดไป ต้องรันใหม่เมื่อเปลี่ยน project เพราะ id ต่างกันตาม project

### ตัวเลือกอื่นของ `import_to_qase.py`

| ตัวเลือก | ใช้เมื่อ |
|---|---|
| `--only <ข้อความ>` | import เฉพาะไฟล์ที่ชื่อมีข้อความนั้น (ลองทีละไฟล์) |
| `--parent-suite-id <id>` | ให้ทุก suite อยู่ใต้โฟลเดอร์ที่มีอยู่แล้วแทนที่จะอยู่ที่ราก project |
| `--send-status` | ส่งคอลัมน์ `status` (ปิดไว้เป็นค่าเริ่มต้น เพราะ workspace ที่ตั้ง status เองมี id ไม่ตรงมาตรฐาน) |
| `--cf-empty "<label>"` | ใช้ option นี้เป็นค่าเริ่มต้นเมื่อเซลล์ `cf_N` ว่าง |
| `--no-id-in-description` | ไม่ใส่บรรทัด `Original ID:` (ตรวจเคสซ้ำได้แม่นน้อยลง) |
| `--batch-size`, `--report`, `--env-file`, `--base-url` | ปรับขนาด batch, ที่เก็บรายงาน, ไฟล์ `.env`, API host |

---

## วิธีใช้ skill ที่ 2: `qase-create-test-run`

### เตรียมชีตผลทดสอบ

ไฟล์ CSV (UTF-8) ที่มีหัวคอลัมน์ตามนี้ ตัวอย่างอยู่ที่ [`examples/result_sheet.example.csv`](examples/result_sheet.example.csv)

| คอลัมน์ | การใช้งาน |
|---|---|
| `TC ID` (จำเป็น) | Qase case id ของ project นี้ เช่น `MAP-123` ค่าอื่น (`001`, `TC_013`, id ของ project อื่น) ทำให้แถวนั้น **ถูกตัดออกจาก run** และแสดงรายการให้เห็น |
| `Test Status` (จำเป็น) | `PASSED`, `FAILED`, `SKIPPED` (รับ `BLOCKED`, `INVALID` ด้วย ไม่สนตัวพิมพ์) ค่าอื่นทำให้หยุดก่อนเขียนอะไรเลย |
| `Test title` | ใช้เทียบกับชื่อเคสใน Qase ตอน `--check` เพื่อกัน id ที่จับคู่ผิด |
| `Test Result Link` | ทุก URL ในเซลล์กลายเป็นลิงก์ `Test Result` ใน comment (หลาย URL = `Test Result 1`, `Test Result 2`) ถ้าว่างจะเขียนว่า `Test Result: no link in the sheet.` |
| `Qase suite` | ใช้สรุปจำนวนต่อ suite เท่านั้น |
| `Linked Bug`, `Old Test Result`, `Note`, `Reclassified`, `ผล automate`, `Result link type` | **ไม่ถูกอ่านและไม่ถูกส่ง** (มีอยู่ในไฟล์ได้) |

ถ้า `TC ID` ในชีตยังไม่ใช่ Qase id ให้รัน `map_sheet_ids_to_qase.py` ตามหัวข้อก่อนหน้า (เคสต้องถูก import เข้า Qase แล้ว)

### พูดกับ Claude

> "สร้าง test run ใน Qase จากไฟล์ผลทดสอบนี้"

Claude จะถาม 4 ข้อ:

```
Test result file path: /Users/me/results.csv
Project path: https://app.qase.io/project/MAP
Test run title: Regression Test Run Oct 2026
Run only the first N rows as a trial (leave empty for all): 5
```

ข้อสุดท้ายคือ `--limit N` ครั้งแรกให้ตอบ 3–5 เพื่อลองก่อน ปล่อยว่างเมื่อจะรันทั้งไฟล์ ชื่อ run ที่ซ้ำกับ run ที่มีอยู่จะถูกปฏิเสธโดยตั้งใจ เพราะการส่งซ้ำจะเพิ่มผลซ้อนในทุกเคส

### ขั้นตอนมาตรฐาน: dry-run → check → apply

**1) dry-run** (ออฟไลน์):

```bash
python3 qase-create-test-run/scripts/create_test_run.py examples/result_sheet.example.csv --project DEMO --title "Regression Oct 2026"
```

```
[DRY-RUN] sheet rows to send: 4; left out (no Qase id): 1
  status: failed 1, passed 2, skipped 1
  WEB > Login      3
  WEB > Profile    1
  LEFT OUT row 6: TC_099 | Case that was not imported | TC ID is not a DEMO-<number> Qase id: not mapped, left out of the run
  note: 1 row(s) have no result link; their comment says so
Sample result:
{
  "case_id": 1,
  "status": "passed",
  "comment": "[Test Result](https://example.com/results/session-001)"
}
Run to create: 'Regression Oct 2026' with 4 case(s)
Nothing was written to Qase. Re-run with --apply to create the run and post the results.
```

**2) check** (อ่านอย่างเดียว) ยืนยันว่า project ถูกต้อง, ทุก case id มีอยู่จริงใน project, title ในชีตตรงกับชื่อเคสใน Qase (กัน id ผิด) และยังไม่มี run ชื่อนี้:

```bash
python3 qase-create-test-run/scripts/create_test_run.py results.csv --project MAP --title "Regression Oct 2026" --check
```

**3) apply** ลองก่อน 5 แถว แล้วตรวจใน Qase ว่าผลถูกต้อง จากนั้นลบ run ทดลองใน Qase และรันจริงทั้งไฟล์:

```bash
python3 qase-create-test-run/scripts/create_test_run.py results.csv --project MAP --title "Trial run" --limit 5 --apply
python3 qase-create-test-run/scripts/create_test_run.py results.csv --project MAP --title "Regression Oct 2026" --apply
```

สคริปต์สร้าง run ด้วยเคสที่จับคู่ได้เท่านั้น แล้วส่งผลทีละ 100 รายการ แยก batch เมื่อโดน `413` ส่งซ้ำทีละรายการเมื่อ batch ถูกปฏิเสธ และหยุดเองเมื่อ 10 รายการแรกล้มเหลวทั้งหมด จบแล้วพิมพ์ลิงก์ run และเขียน `out/run-report.json`

**ถ้าหยุดกลางทางหรือบางผลส่งไม่สำเร็จ** รันซ้ำด้วย `--run-id <เลข run ที่พิมพ์ตอนท้าย>` เคสที่มีผลใน run นั้นแล้วจะถูกข้าม จึงไม่มีผลซ้ำ

### ตัวเลือกอื่นของ `create_test_run.py`

| ตัวเลือก | ใช้เมื่อ |
|---|---|
| `--description`, `--tag` (ใช้ซ้ำได้), `--environment-id`, `--milestone-id` | ใส่ข้อมูลเพิ่มให้ run |
| `--comment-style plain` | ถ้า Qase แสดง comment เป็นข้อความดิบ `[Test Result](url)` แทนที่จะเป็นลิงก์ จะเปลี่ยนเป็น `Test Result` ตามด้วย URL บรรทัดละอัน |
| `--allow-title-mismatch` | ยอมรับกรณี title ในชีตไม่ตรงกับ Qase (ใช้เมื่อแน่ใจว่า id ถูกแล้วเท่านั้น) |
| `--report`, `--env-file`, `--base-url` | ที่เก็บรายงาน, ไฟล์ `.env`, API host |

---

## ตัวอย่าง flow ครบวงจร

สมมติมีโฟลเดอร์ `testcases/` (CSV) และชีตผลทดสอบ `results.csv` และ project คือ `MAP`

```bash
python3 qase-testcase/scripts/import_to_qase.py testcases --project MAP --check --on-duplicate skip
python3 qase-testcase/scripts/import_to_qase.py testcases --project MAP --apply --on-duplicate skip
python3 qase-testcase/scripts/map_sheet_ids_to_qase.py results.csv --project MAP --write
python3 qase-create-test-run/scripts/create_test_run.py results.csv --project MAP --title "Trial run" --limit 5 --apply
python3 qase-create-test-run/scripts/create_test_run.py results.csv --project MAP --title "Regression Oct 2026" --apply
```

---

## แก้ปัญหาที่เจอบ่อย

| อาการ | สาเหตุและวิธีแก้ |
|---|---|
| `QASE_API_TOKEN is not set` | ไม่มี token สคริปต์อ่านจาก environment หรือไฟล์ `.env` ใน **โฟลเดอร์ที่รันคำสั่ง** ตรวจว่าไฟล์อยู่ถูกที่ หรือใช้ `--env-file` รูปแบบในไฟล์ต้องเป็น `KEY=VALUE` ล้วน ไม่ใส่ `export` และไม่ต่อท้ายด้วย comment |
| `401` | token ผิด หมดอายุ หรือถูก revoke สร้างใหม่ใน Qase |
| `403` | token ไม่มีสิทธิ์ใน project นี้ หรือ role เป็นอ่านอย่างเดียว |
| `404` ตอนอ่าน project | project code ผิด ใช้ code ตัวพิมพ์ใหญ่จาก URL (`/project/MAP` → `MAP`) |
| `422` (เช่น `Allowed values: 0, 1`) | Qase ปฏิเสธค่าของ field นั้น อ่านเหตุผลที่สคริปต์พิมพ์ต่อท้ายชื่อไฟล์ แล้วลองทีละไฟล์ด้วย `--only` ใน project ทดสอบก่อน |
| `cf_4: label ... not found` | ชื่อ option ในเซลล์ไม่มีใน project สคริปต์พิมพ์รายการที่ใช้ได้ให้ แก้เซลล์ให้ตรง |
| `429` | ชนข้อจำกัดอัตราเรียก (แผน Free 150 ครั้ง/นาที) สคริปต์รอตาม `Retry-After` แล้วลองใหม่เอง แค่ใช้เวลานานขึ้น |
| `507` | พื้นที่เก็บข้อมูลของ workspace เต็ม |
| run ชื่อนี้มีอยู่แล้ว | ตั้งชื่อ run ใหม่ หรือใช้ `--run-id` เพื่อส่งผลที่ขาดเข้า run เดิม |
| แถวหายจาก run (`LEFT OUT`) | `TC ID` ไม่ใช่ `<CODE>-<เลข>` ของ project นี้ รัน `map_sheet_ids_to_qase.py` หรือแก้ชีต |
| `unrecognized arguments: # ...` ใน zsh | วางคำสั่งที่มี comment ต่อท้ายบรรทัด zsh แบบ interactive ไม่ถือ `#` เป็น comment ให้ลบส่วนที่ขึ้นต้นด้วย `#` ออก |
| ภาษาไทยเพี้ยนเมื่อเปิด CSV ใน Excel | บันทึกเป็น *CSV UTF-8* จาก Excel หรือ Google Sheets (File → Download → CSV) |
| Claude Desktop เรียก `api.qase.io` ไม่ได้ | sandbox ถูกจำกัดเครือข่าย ให้รัน `--check` / `--apply` ใน terminal ของคุณ (ดูหัวข้อติดตั้ง B) |

macOS บางเครื่องมีแต่ `python3` ให้แทน `python` ด้วย `python3` ในทุกคำสั่ง

---

## ความปลอดภัย

- **token เป็นความลับ** อ่านจาก environment หรือ `.env` เท่านั้น ไม่รับทางบรรทัดคำสั่ง และไม่ถูกพิมพ์ลงรายงาน `.env` อยู่ใน `.gitignore` แล้ว ส่วนไฟล์ที่ควร commit มีเพียง `.env.example` ที่ไม่มีค่าจริง
- ถ้า token หลุด (วางในแชท, commit ผิด) ให้ revoke ทันทีที่ Qase (Profile → API tokens) แล้วสร้างใหม่ skill ถูกตั้งให้ไม่นำ token ที่ผู้ใช้วางในแชทไปใช้
- การเขียนลง Qase ย้อนกลับด้วยสคริปต์ไม่ได้ (ไม่มีคำสั่งลบ) ต้องลบเคสหรือ run ใน Qase เอง จึงมีลำดับ dry-run → check → apply เสมอ
- โฟลเดอร์ `out/` (รายงาน) และ `dist/` (zip) อยู่ใน `.gitignore` เพราะอาจมีชื่อเคสและลิงก์ผลของงานจริง

## สถานะการทดสอบและข้อจำกัด

**ยืนยันแล้วกับ Qase จริง:** import เคสทั้งโฟลเดอร์ (suite / sub suite, `cf_4`, `replace` / `skip`), การจับคู่ id ในชีตผลทดสอบ และการสร้าง test run พร้อมส่งผลต่อเคส

**ยังไม่ได้ยืนยัน:** การส่งซ้ำด้วย `--run-id` กับ Qase จริง (พึ่ง `GET /result?run=`) และการแสดงผลของลิงก์รูปแบบ Markdown `[Test Result](url)` ในช่อง comment ของ Qase ให้เปิด run ทดลองตรวจก่อน ถ้าไม่เป็นลิงก์ ให้ใช้ `--comment-style plain`

**ยังไม่รองรับ:**

- ไฟล์แนบและรูปภาพ (ลิงก์ผลอยู่ใน comment เท่านั้น), shared steps, Gherkin, parameters
- เวลาที่ใช้ทดสอบ, defect และ step ต่อผล ในการส่งผลทดสอบ
- workspace ที่ตั้ง result status เอง (รองรับเฉพาะ 5 status มาตรฐาน)
- การย้ายเคสที่ import ไปแล้วไปโฟลเดอร์อื่น (การ import เข้าโฟลเดอร์ใหม่จะสร้างเคสใหม่)

ชุดทดสอบอัตโนมัติใช้ Qase จำลองในเครื่อง จึงพิสูจน์ได้ว่า logic และรูปแบบ request ถูก แต่พิสูจน์พฤติกรรมของ Qase จริงไม่ได้ ดังนั้นลองกับ project ทดสอบ 3–5 แถวก่อนเสมอ

## พัฒนาและรันเทสต์

```bash
pip install -r requirements-dev.txt
python3 -m pytest -q
```

CI (`.github/workflows/tests.yml`) รันเทสต์เดียวกันทุกครั้งที่ push หรือเปิด pull request ถ้าแก้ `qase_api.py` ต้องแก้ให้เหมือนกันทั้งสองสำเนา (เทสต์จะล้มถ้าต่างกัน) หลังแก้ skill ให้ build zip ใหม่ด้วย `python3 tools/build_skill_zips.py` ก่อนอัปโหลดใน Claude Desktop อีกครั้ง
