"""Shared helpers for the qase-testcase skill.

Everything that both the converter and the importer need lives here:
column aliases, value normalisation, step parsing, the canonical case
format (plain dicts that serialise to JSON) and a tiny .env loader.

Only the standard library is required here.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

# --------------------------------------------------------------------------
# Qase enums
# --------------------------------------------------------------------------
# Labels used in the canonical format -> accepted by Qase CSV as well.
ENUM_LABELS: Dict[str, List[str]] = {
    "priority": ["undefined", "high", "medium", "low"],
    "severity": ["undefined", "blocker", "critical", "major", "normal", "minor", "trivial"],
    "type": ["other", "functional", "smoke", "regression", "security", "usability",
             "performance", "acceptance", "compatibility", "integration", "exploratory"],
    "behavior": ["undefined", "positive", "negative", "destructive"],
    "automation": ["is-not-automated", "to-be-automated", "automated"],
    "status": ["draft", "actual", "deprecated"],
    "layer": ["unknown", "e2e", "api", "unit"],
}

# OFFLINE FALLBACK ONLY (dry-run without a token). The importer always asks
# GET /system_field for the real option ids when it talks to Qase, because the
# integer ids are not documented in the public client and can differ per
# workspace. Treat these numbers as "best known defaults", not as truth.
FALLBACK_IDS: Dict[str, Dict[str, int]] = {
    "priority": {"undefined": 0, "high": 1, "medium": 2, "low": 3},
    "severity": {"undefined": 0, "blocker": 1, "critical": 2, "major": 3,
                 "normal": 4, "minor": 5, "trivial": 6},
    "type": {"other": 1, "functional": 2, "smoke": 3, "regression": 4, "security": 5,
             "usability": 6, "performance": 7, "acceptance": 8, "compatibility": 9,
             "integration": 10, "exploratory": 11},
    "behavior": {"undefined": 0, "positive": 1, "negative": 2, "destructive": 3},
    "status": {"actual": 0, "draft": 1, "deprecated": 2},
    "layer": {"unknown": 0, "e2e": 1, "api": 2, "unit": 3},
}

# Friendly synonyms people actually type in QA sheets.
VALUE_SYNONYMS: Dict[str, Dict[str, str]] = {
    "priority": {"p1": "high", "p2": "medium", "p3": "low", "p4": "low", "critical": "high",
                 "normal": "medium", "urgent": "high", "สูง": "high", "กลาง": "medium",
                 "ปานกลาง": "medium", "ต่ำ": "low"},
    "severity": {"s1": "blocker", "s2": "critical", "s3": "major", "s4": "minor",
                 "high": "major", "medium": "normal", "low": "minor", "moderate": "normal",
                 "สูง": "major", "กลาง": "normal", "ปานกลาง": "normal", "ต่ำ": "minor"},
    "type": {"func": "functional", "functionality": "functional", "ui": "usability",
             "ux": "usability", "perf": "performance", "sec": "security", "e2e": "functional",
             "sanity": "smoke", "regression test": "regression"},
    "behavior": {"pos": "positive", "neg": "negative", "happy path": "positive",
                 "negative test": "negative", "positive test": "positive"},
    "automation": {"manual": "is-not-automated", "no": "is-not-automated",
                   "not automated": "is-not-automated", "yes": "automated",
                   "auto": "automated", "planned": "to-be-automated",
                   "to be automated": "to-be-automated", "tobeautomated": "to-be-automated"},
    "status": {"active": "actual", "ready": "actual", "approved": "actual",
               "wip": "draft", "obsolete": "deprecated"},
    "layer": {"ui": "e2e", "end-to-end": "e2e", "end to end": "e2e"},
}

# --------------------------------------------------------------------------
# Source-column aliases (matched after normalising the header text)
# --------------------------------------------------------------------------
def norm_header(text: Any) -> str:
    """Lower-case and strip spaces/punctuation so 'Test Case ID' == 'testcaseid'."""
    return re.sub(r"[\s_\-./:()\[\]#*]+", "", str(text or "").strip().lower())


COLUMN_ALIASES: Dict[str, List[str]] = {
    "id": ["id", "tcid", "testcaseid", "caseid", "tcno", "ref", "key", "testid", "รหัส", "เลขที่เทสเคส", "รหัสเทสเคส"],
    "title": ["title", "testcase", "testcasename", "testcasetitle", "testscenario", "scenario",
              "summary", "name", "testname", "ชื่อเทสเคส", "ชื่อtestcase", "หัวข้อ",
              "สถานการณ์ทดสอบ", "กรณีทดสอบ", "เทสเคส"],
    "suite": ["suite", "testsuite", "module", "feature", "section", "folder", "component",
              "group", "epic", "screen", "หมวด", "หมวดหมู่", "โมดูล", "ฟีเจอร์", "ฟังก์ชัน"],
    "sub_suite": ["subsuite", "subtestsuite", "subfolder", "submodule", "subfeature", "subsection", "ซับสูท"],
    "description": ["description", "desc", "details", "detail", "objective", "คำอธิบาย", "รายละเอียด"],
    "preconditions": ["precondition", "preconditions", "prerequisite", "prerequisites",
                      "prereq", "เงื่อนไขก่อนทดสอบ", "เงื่อนไขเบื้องต้น"],
    "postconditions": ["postcondition", "postconditions"],
    "steps": ["steps", "teststeps", "step", "procedure", "testprocedure", "action", "actions",
              "stepsactions", "stepactions", "ขั้นตอน", "ขั้นตอนการทดสอบ", "วิธีทดสอบ"],
    "expected": ["expected", "expectedresult", "expectedresults", "expectedoutcome",
                 "expectedbehavior", "stepsresult", "stepsresults", "result", "ผลที่คาดหวัง",
                 "ผลลัพธ์ที่คาดหวัง", "ผลลัพธ์"],
    "data": ["testdata", "data", "input", "inputdata", "stepsdata", "ข้อมูลทดสอบ"],
    "priority": ["priority", "pri", "ความสำคัญ"],
    "severity": ["severity", "sev", "ความรุนแรง"],
    "type": ["type", "testtype", "category", "ประเภท", "ประเภทการทดสอบ"],
    "behavior": ["behavior", "behaviour", "positivenegative", "casetype"],
    "automation": ["automation", "automationstatus", "automated", "manualauto", "manualautomation"],
    # NOTE: plain "status" is NOT aliased on purpose: in QA sheets it usually
    # means execution status (Pass/Fail), which is not a Qase case status.
    "status": ["casestatus", "tcstatus", "qasestatus", "testcasestatus"],
    "layer": ["layer", "testlayer"],
    "tags": ["tags", "tag", "labels", "label", "keywords", "แท็ก"],
    "milestone": ["milestone"],
}

CANONICAL_FIELDS = list(COLUMN_ALIASES.keys())

# --------------------------------------------------------------------------
# Value normalisation
# --------------------------------------------------------------------------

def clean(text: Any) -> str:
    """Stringify a cell, normalise newlines, strip. None/NaN -> ''."""
    if text is None:
        return ""
    s = str(text)
    if s.lower() == "nan":
        return ""
    return s.replace("\r\n", "\n").replace("\r", "\n").strip()


def normalize_enum(field: str, raw: Any, extra_map: Optional[Dict[str, str]] = None) -> Optional[str]:
    """Return a canonical enum label for `field`, or None when it can't be mapped."""
    s = clean(raw).lower()
    if not s:
        return None
    labels = ENUM_LABELS[field]
    if extra_map:
        lowered = {k.lower(): v for k, v in extra_map.items()}
        if s in lowered:
            s = lowered[s].lower()
    if s in labels:
        return s
    s2 = VALUE_SYNONYMS.get(field, {}).get(s)
    if s2 in labels:
        return s2
    s3 = s.replace("_", "-").replace(" ", "-")
    if s3 in labels:
        return s3
    return None


def split_tags(raw: Any) -> List[str]:
    s = clean(raw)
    if not s:
        return []
    out, seen = [], set()
    for t in re.split(r"[,;\n]+", s):
        t = t.strip()
        if t and t.lower() not in seen:
            seen.add(t.lower())
            out.append(t)
    return out


def split_suite_path(raw: Any, sep: str = "/") -> List[str]:
    s = clean(raw)
    if not s:
        return []
    seps = {sep, ">", "/", "\\"} if sep else {">", "/", "\\"}
    pattern = "|".join(re.escape(x) for x in sorted(seps, key=len, reverse=True))
    return [p.strip() for p in re.split(pattern, s) if p.strip()]


# --------------------------------------------------------------------------
# Step parsing
# --------------------------------------------------------------------------
_NUMBERED = re.compile(r"^\s*(?:step\s*)?(\d{1,3})\s*[.)\]:\-]\s*(.*)$", re.IGNORECASE)
_NUMBERED_PLAIN = re.compile(r"^\s*(\d{1,3})\s+(\S.*)$")      # '1 open the page' (no punctuation)
_BULLET = re.compile(r"^\s*[-*\u2022]\s+(.*)$")
# A cell that holds only one of these means "nothing here" (e.g. '5 -' as a filler expected result).
BLANK_VALUES = {"-", "\u2013", "\u2014"}


def parse_numbered_list(raw: Any, blank_values=BLANK_VALUES) -> List[str]:
    """Split a multi-line cell into items.

    Handles '1. do x', '2) do y', 'Step 3: ...', '1 do z' (only when the numbers run 1,2,3...),
    bullets and plain lines. A line that does not start a new item is appended to the previous
    item (so wrapped text inside one step survives). Items that are just '-' are kept as empty
    strings so positions still line up with the steps.
    """
    text = clean(raw)
    if not text:
        return []
    lines = [l for l in text.split("\n") if l.strip()]
    # 'N text' numbering is ambiguous ('100 users ...'), so accept it only for a clean 1..n run of >= 2 lines
    plain_nums = []
    for l in lines:
        if l.startswith((" ", "\t")):
            continue
        m = _NUMBERED_PLAIN.match(l)
        plain_nums.append(int(m.group(1)) if m else None)
    use_plain = (len(plain_nums) >= 2 and all(n is not None for n in plain_nums)
                 and plain_nums == list(range(1, len(plain_nums) + 1)))
    items: List[str] = []
    for line in lines:
        m = _NUMBERED.match(line)
        mp = _NUMBERED_PLAIN.match(line) if use_plain else None
        b = _BULLET.match(line)
        if m:
            items.append(m.group(2).strip())
        elif mp:
            items.append(mp.group(2).strip())
        elif b:
            items.append(b.group(1).strip())
        elif items and line.startswith((" ", "\t")):
            items[-1] += "\n" + line.strip()          # indented continuation
        else:
            items.append(line.strip())
    out = ["" if i in blank_values else i for i in items]
    return out if any(out) else []


def pair_steps(actions: List[str], expected: List[str], data: List[str]) -> (List[Dict[str, str]], List[str]):
    """Zip action / expected / data lists into Qase step dicts.

    Rules (documented in references/column-mapping.md):
      * same length         -> pair by index
      * 1 expected, n>1 act -> the single expected result goes on the LAST step
      * 1 data,     n>1 act -> the single data goes on the FIRST step
      * otherwise           -> pair by index, surplus text is appended to the last step
    Returns (steps, warnings).
    """
    warnings: List[str] = []
    n = len(actions)
    if n == 0:
        if expected or data:
            warnings.append("expected/data present but no step actions; they were dropped")
        return [], warnings
    steps = [{"action": a, "expected_result": "", "data": ""} for a in actions]

    def spread(values: List[str], key: str, single_goes_to: int) -> None:
        if not values:
            return
        if len(values) == n:
            for i, v in enumerate(values):
                steps[i][key] = v
        elif len(values) == 1:
            steps[single_goes_to][key] = values[0]
        else:
            for i, v in enumerate(values[:n]):
                steps[i][key] = v
            extra = "\n".join(values[n:])
            if extra:
                steps[-1][key] = (steps[-1][key] + "\n" + extra).strip()
            warnings.append(
                f"{key}: {len(values)} items for {n} steps; paired by index and appended surplus to last step")

    spread(expected, "expected_result", n - 1)
    spread(data, "data", 0)
    return steps, warnings


# --------------------------------------------------------------------------
# Canonical case format
# --------------------------------------------------------------------------

def new_case() -> Dict[str, Any]:
    return {
        "source_id": "", "source_ref": "", "title": "", "description": "",
        "preconditions": "", "postconditions": "", "suite_path": [],
        "priority": None, "severity": None, "type": None, "behavior": None,
        "automation": None, "status": None, "layer": None, "tags": [],
        "steps": [], "custom_field": {},
    }


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# Qase CSV reading (v1 style; v2 best effort)
# --------------------------------------------------------------------------

def _first(row: Dict[str, str], *names: str) -> str:
    for n in names:
        if n in row and clean(row[n]):
            return row[n]
    return ""


def read_qase_csv(path: Path) -> (List[Dict[str, Any]], List[str]):
    """Read a Qase-format CSV into canonical cases.

    Suite rows (suite_without_cases == 1) define the hierarchy through
    suite_id / suite_parent_id; test rows reference them.
    Step cells are read as numbered lines ('1. action'). If a v2 export uses a
    different in-cell encoding the text is kept verbatim and a warning is
    emitted - prefer the JSON path for those files.
    """
    warnings: List[str] = []
    raw = Path(path).read_text(encoding="utf-8-sig")
    reader = csv.DictReader(io.StringIO(raw, newline=""))
    fieldnames = reader.fieldnames or []
    if not fieldnames:
        raise ValueError("CSV has no header row")
    is_v2 = fieldnames[0].strip().lower() == "v2.id"
    suites: Dict[str, Dict[str, str]] = {}
    case_rows: List[Dict[str, str]] = []
    for row in reader:
        if clean(row.get("suite_without_cases")) in ("1", "true", "yes"):
            suites[clean(row.get("suite_id"))] = {
                "title": clean(row.get("suite")), "parent": clean(row.get("suite_parent_id"))}
        else:
            case_rows.append(row)

    def path_for(sid: str) -> List[str]:
        out, seen = [], set()
        while sid and sid in suites and sid not in seen:
            seen.add(sid)
            out.append(suites[sid]["title"])
            sid = suites[sid]["parent"]
        return list(reversed(out))

    cases = []
    for i, row in enumerate(case_rows, start=2):
        title = clean(row.get("title"))
        if not title:
            continue
        c = new_case()
        c["source_id"] = clean(_first(row, "v2.id", "id"))
        c["source_ref"] = f"csv row {i}"
        c["title"] = title
        c["description"] = clean(row.get("description"))
        c["preconditions"] = clean(row.get("preconditions"))
        c["postconditions"] = clean(row.get("postconditions"))
        c["tags"] = split_tags(row.get("tags"))
        for f in ("priority", "severity", "type", "behavior", "automation", "status", "layer"):
            v = normalize_enum(f, row.get(f))
            if clean(row.get(f)) and v is None:
                warnings.append(f"{c['source_ref']}: unknown {f} '{row.get(f)}' ignored")
            c[f] = v
        sid = clean(row.get("suite_id"))
        if sid and sid in suites:                       # Qase UI format: suite rows + ids
            c["suite_path"] = path_for(sid)
        else:                                           # flat format: suite [+ sub_suite], or 'suite|sub' in one cell
            top = [p.strip() for p in clean(row.get("suite")).split("|") if p.strip()]
            sub = [p.strip() for p in clean(row.get("sub_suite")).split("|") if p.strip()]
            c["suite_path"] = top + sub
        for col, val in row.items():                    # cf_<id> columns: raw text, resolved against the project later
            m = re.fullmatch(r"cf_(\d+)", (col or "").strip().lower())
            if m:
                c["custom_field"][m.group(1)] = clean(val)
        actions = parse_numbered_list(_first(row, "steps_actions"))
        expected = parse_numbered_list(_first(row, "steps_result", "steps_results"))
        data = parse_numbered_list(_first(row, "steps_data"))
        c["steps"], w = pair_steps(actions, expected, data)
        warnings += [f"{c['source_ref']}: {x}" for x in w]
        if is_v2 and (actions or expected):
            warnings.append(f"{c['source_ref']}: v2 CSV steps read as plain numbered lines; verify the result")
        c["steps_type"] = clean(row.get("steps_type")) or "classic"
        cases.append(c)
    # de-duplicate the v2 warning
    warnings = list(dict.fromkeys(warnings))
    return cases, warnings


# --------------------------------------------------------------------------
# .env loader (no dependency on python-dotenv)
# --------------------------------------------------------------------------

def load_dotenv(path: Optional[Path] = None) -> None:
    """Load KEY=VALUE pairs into os.environ without overriding existing values."""
    candidates = [Path(path)] if path else [Path.cwd() / ".env"]
    for p in candidates:
        if not p.is_file():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
