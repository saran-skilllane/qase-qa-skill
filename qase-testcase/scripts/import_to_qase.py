#!/usr/bin/env python3
"""Import test cases into Qase through the REST API.

Input : a folder of Qase-style CSVs, one CSV, or qase-cases.json (from convert_to_qase.py)
Mode  : DRY-RUN by default (offline, no token needed). --check adds read-only API calls and plans
        duplicates. --apply writes to Qase.

Suites: CSV columns `suite` and optional `sub_suite` (or one cell 'Suite|Sub suite') become folders;
        missing folders are created, existing ones are reused.
Custom fields: columns named cf_<id> (e.g. cf_4). For select-type fields the option label in the
        cell is turned into the option id of THIS project at run time.
Duplicates: a case already in the target suite (same title, and same 'Original ID' when the CSV has
        an id column) is left untouched by default (--on-duplicate skip); --on-duplicate replace
        overwrites it with the file's values.

Environment (or a .env file in the current directory):
  QASE_API_TOKEN     API token  (never pass it on the command line, never commit it)
  QASE_PROJECT_CODE  optional default for --project
  QASE_API_BASE      optional, default https://api.qase.io/v1 (https only)

Examples
  python import_to_qase.py ./testcases --project https://app.qase.io/project/MAP            # dry-run
  python import_to_qase.py ./testcases --project MAP --check                                # + read-only plan
  python import_to_qase.py ./testcases --project MAP --apply                                # create; keep existing as is (default)
  python import_to_qase.py ./testcases --project MAP --apply --on-duplicate replace         # create; replace existing
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qase_common as qc  # noqa: E402
from qase_api import QaseClient, QaseError, load_dotenv, project_code  # noqa: E402

ENUM_FIELDS = ["priority", "severity", "type", "behavior", "layer", "status"]
ORIGINAL_ID = re.compile(r"^\s*Original ID:\s*(\S+)", re.IGNORECASE | re.MULTILINE)
SELECT_TYPES = {"selectbox", "radio", "multiselect", "3", "5", "6"}
EMPTY_TEXT = "empty value"


MAX_TITLE = 255
ABORT_AFTER_FAILURES = 10          # stop the run when this many cases failed and none succeeded


def shorten_title(title: str) -> str:
    """Cut at a word boundary (when there is one near the end) and add an ellipsis; total <= 255."""
    t = " ".join(title.split())
    if len(t) <= MAX_TITLE:
        return t
    cut = t[:MAX_TITLE - 1].rstrip()
    sp = cut.rfind(" ")
    if sp > MAX_TITLE - 40:
        cut = cut[:sp].rstrip()
    return cut + "\u2026"


def norm(s: Any) -> str:
    return " ".join(str(s or "").split()).casefold()


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------

def load_cases(source: Path, only: Optional[str]) -> Tuple[List[Dict[str, Any]], List[str], List[str]]:
    """Return (cases, warnings, file names in order). Each case gets source_file."""
    if source.is_dir():
        files = sorted(p for p in source.iterdir()
                       if p.is_file() and p.suffix.lower() in (".csv", ".json") and not p.name.startswith(("_", ".")))
        if only:
            files = [p for p in files if only.lower() in p.name.lower()]
    elif source.is_file():
        files = [source]
    else:
        raise SystemExit(f"Test case path not found: {source}")
    if not files:
        raise SystemExit(f"No .csv / .json files found in {source}" + (f" matching '{only}'" if only else ""))
    cases: List[Dict[str, Any]] = []
    warnings: List[str] = []
    for f in files:
        if f.suffix.lower() == ".csv":
            cs, w = qc.read_qase_csv(f)
            warnings += [f"{f.name}: {x}" for x in w]
        else:
            cs = qc.read_json(f)["cases"]
        for c in cs:
            c["source_file"] = f.name
            c["source_ref"] = f"{f.name} {c.get('source_ref') or ''}".strip()
        cases += cs
    return cases, warnings, [f.name for f in files]


# --------------------------------------------------------------------------
# System enum ids (priority, severity, type, ...)
# --------------------------------------------------------------------------

def _key(s: Any) -> str:
    return str(s or "").strip().lower().replace("_", "-").replace(" ", "-")


def resolve_enum_ids(system_fields: List[Dict[str, Any]]) -> Dict[str, Dict[str, int]]:
    """Build {field: {label: id}} from GET /system_field (slug or title of each option)."""
    out: Dict[str, Dict[str, int]] = {}
    for f in system_fields:
        slug = _key(f.get("slug") or f.get("title"))
        if slug not in ENUM_FIELDS:
            continue
        table = out.setdefault(slug, {})
        for opt in f.get("options") or []:
            if opt.get("id") is None:
                continue
            for k in (opt.get("slug"), opt.get("title")):
                if k:
                    table.setdefault(_key(k), int(opt["id"]))
    return out


def merge_with_fallback(resolved: Dict[str, Dict[str, int]],
                        allow_fallback: bool) -> Tuple[Dict[str, Dict[str, int]], List[str]]:
    """Offline dry-run may use the built-in fallback ids. Talking to a real workspace never does:
    a field Qase did not describe is left unset rather than guessed."""
    notes: List[str] = []
    merged: Dict[str, Dict[str, int]] = {}
    for field in ENUM_FIELDS:
        if resolved.get(field):
            merged[field] = resolved[field]
        elif allow_fallback:
            merged[field] = dict(qc.FALLBACK_IDS[field])
        else:
            merged[field] = {}
            notes.append(f"'{field}' options not returned by /system_field; that field will be left unset")
    return merged, notes


# --------------------------------------------------------------------------
# Custom fields (cf_<id>)
# --------------------------------------------------------------------------

def parse_options(value: Any) -> List[Tuple[int, str]]:
    """[(option_id, title)] from a custom field's `value`: list, JSON string, or {"options": [...]}."""
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            return []
    if isinstance(value, dict):
        value = value.get("options") or value.get("values") or []
    out: List[Tuple[int, str]] = []
    if isinstance(value, list):
        for o in value:
            if isinstance(o, dict) and o.get("id") is not None:
                title = o.get("title") or o.get("name") or o.get("value")
                if title:
                    out.append((o["id"], str(title)))
    return out


def resolve_custom_fields(client: QaseClient, cases: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """For every cf_<id> used by the cases, read the field from THIS project/workspace."""
    used = sorted({k for c in cases for k in (c.get("custom_field") or {})}, key=int)
    if not used:
        return {}
    fields = {str(f.get("id")): f for f in client.get_custom_fields()}
    specs: Dict[str, Dict[str, Any]] = {}
    for fid in used:
        f = fields.get(fid)
        if f is None:
            raise SystemExit(f"Column cf_{fid}: custom field id {fid} not found in Qase. "
                             f"Fields available: {[(k, v.get('title')) for k, v in fields.items()]}")
        opts = parse_options(f.get("value"))
        ftype = str(f.get("type", "")).lower()
        is_select = bool(opts) or ftype in SELECT_TYPES
        if is_select and not opts:
            raise SystemExit(f"Column cf_{fid}: could not read the options of '{f.get('title')}'. "
                             f"Raw field from Qase:\n{json.dumps(f, ensure_ascii=False, indent=2)}")
        specs[fid] = {
            "key": str(f.get("internal_id") or f["id"]), "title": f.get("title"),
            "multi": ftype in ("multiselect", "6"), "required": bool(f.get("is_required")),
            "options": {norm(t): i for i, t in opts} if is_select else None,
            "labels": [t for _, t in opts],
        }
    return specs


def custom_field_payload(case: Dict[str, Any], specs: Optional[Dict[str, Dict[str, Any]]],
                         empty_policy: str, errors: List[str], empties: Dict[str, int]) -> Dict[str, str]:
    raw_fields = case.get("custom_field") or {}
    out: Dict[str, str] = {}
    for fid, raw in raw_fields.items():
        text = qc.clean(raw)
        blank = text == "" or norm(text) == EMPTY_TEXT
        if specs is None:                                  # offline dry-run preview
            if not blank:
                out[fid] = f"<option id of '{text}'>"
            continue
        spec = specs[fid]
        if spec["options"] is None:                        # free text / number / url ...
            if not blank:
                out[spec["key"]] = text
            continue
        if blank:
            if empty_policy == "omit":                     # Qase shows this as "Empty value"
                empties[fid] = empties.get(fid, 0) + 1
                continue
            text = empty_policy
        ids = []
        for label in (text.split(",") if spec["multi"] else [text]):
            ident = spec["options"].get(norm(label))
            if ident is None:
                errors.append(f"{case['source_ref']}: cf_{fid} '{label.strip()}' is not an option of "
                              f"'{spec['title']}' (allowed: {', '.join(spec['labels'])})")
            else:
                ids.append(str(ident))
        if ids:
            out[spec["key"]] = ",".join(ids)
    return out


# --------------------------------------------------------------------------
# Payload building
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class PayloadRules:
    """How a case becomes a Qase request body in this project."""
    enum_ids: Dict[str, Dict[str, int]]
    send_status: bool
    id_in_description: bool


def build_payload(c: Dict[str, Any], rules: PayloadRules, suite_id: Optional[int],
                  cf: Dict[str, str], warnings: List[str]) -> Dict[str, Any]:
    p: Dict[str, Any] = {"title": c["title"]}
    desc = qc.clean(c.get("description"))
    if c.get("full_title"):
        desc = f"Full title: {c['full_title']}" + (f"\n{desc}" if desc else "")
    if rules.id_in_description and c.get("source_id"):
        desc = f"Original ID: {c['source_id']}" + (f"\n{desc}" if desc else "")
    if desc:
        p["description"] = desc
    for f in ("preconditions", "postconditions"):
        if c.get(f):
            p[f] = c[f]
    for f in ENUM_FIELDS:
        if f == "status" and not rules.send_status:
            continue                                       # workspaces with custom statuses reject the default ids
        label = c.get(f)
        if not label:
            continue
        ident = rules.enum_ids[f].get(_key(label))
        if ident is None:
            warnings.append(f"{c.get('source_ref') or c['title']}: {f} '{label}' unknown to Qase; left unset")
        else:
            p[f] = ident
    auto = c.get("automation")
    if auto in ("is-not-automated", "to-be-automated", "automated"):
        # Workspaces where "automation" is deprecated ignore it and read isManual / isToBeAutomated instead;
        # those take the integers 0/1 (booleans are refused with 422 "Allowed values: 0, 1").
        p["automation"] = {"is-not-automated": 0, "to-be-automated": 1, "automated": 2}[auto]
        p["isManual"] = 0 if auto == "automated" else 1
        p["isToBeAutomated"] = 1 if auto == "to-be-automated" else 0
    if suite_id:
        p["suite_id"] = suite_id
    if c.get("tags"):
        p["tags"] = c["tags"]
    if cf:
        p["custom_field"] = cf
    steps = []
    for i, s in enumerate(c.get("steps", []), start=1):
        st: Dict[str, Any] = {"action": s.get("action", ""), "position": i}
        if s.get("expected_result"):
            st["expected_result"] = s["expected_result"]
        if s.get("data"):
            st["data"] = s["data"]
        steps.append(st)
    if steps:
        p["steps"] = steps
        p["steps_type"] = "classic"
    return p


# --------------------------------------------------------------------------
# Suites
# --------------------------------------------------------------------------

def suite_paths(cases: List[Dict[str, Any]]) -> List[Tuple[str, ...]]:
    """All distinct suite paths incl. every ancestor, parents before children."""
    seen: Dict[Tuple[str, ...], None] = {}
    for c in cases:
        p = tuple(c.get("suite_path") or [])
        for d in range(1, len(p) + 1):
            seen.setdefault(p[:d], None)
    return sorted(seen, key=lambda t: (len(t), t))


@dataclass
class SuiteLayout:
    """Suite id per suite path. Paths in `pre_existing` existed before this run, so only they can hold
    duplicates; `root_id` receives the cases that have no suite."""
    ids: Dict[Tuple[str, ...], Optional[int]]
    pre_existing: Set[Tuple[str, ...]]
    reused: int
    created: int
    root_id: Optional[int]

    def suite_for(self, path: Tuple[str, ...]) -> Optional[int]:
        return self.ids.get(path) if path else self.root_id


def ensure_suites(client: Optional[QaseClient], code: str, paths: List[Tuple[str, ...]],
                  root_id: Optional[int], apply: bool) -> SuiteLayout:
    """Reuse existing suites, create the missing ones (only with --apply), and count both."""
    existing: Dict[Tuple[int, str], int] = {}
    if client is not None:
        for s in client.list_suites(code):
            existing[(int(s.get("parent_id") or 0), _key(s["title"]))] = int(s["id"])
    ids: Dict[Tuple[str, ...], Optional[int]] = {}
    pre_existing: Set[Tuple[str, ...]] = set()
    reused = created = 0
    for path in paths:
        parent = ids.get(path[:-1]) if len(path) > 1 else root_id
        k = (int(parent or 0), _key(path[-1]))
        if len(path) > 1 and parent is None:
            ids[path] = None                               # parent does not exist yet (check mode)
            created += 1
        elif k in existing:
            ids[path] = existing[k]
            pre_existing.add(path)
            reused += 1
        elif apply and client is not None:
            ids[path] = client.create_suite(code, path[-1], parent)
            existing[k] = ids[path]  # type: ignore[assignment]
            created += 1
        else:
            ids[path] = None
            created += 1                                   # would be created
    return SuiteLayout(ids, pre_existing, reused, created, root_id)


# --------------------------------------------------------------------------
# Duplicates
# --------------------------------------------------------------------------

def index_existing(client: QaseClient, code: str, suite_id: int) -> Dict[str, List[Dict[str, Any]]]:
    idx: Dict[str, List[Dict[str, Any]]] = {}
    for e in client.list_cases(code, suite_id):
        if e.get("suite_id") not in (None, suite_id):      # ignore cases of child suites
            continue
        m = ORIGINAL_ID.search(e.get("description") or "")
        idx.setdefault(norm(e.get("title")), []).append(
            {"id": e["id"], "orig": m.group(1) if m else "", "used": False})
    return idx


def find_duplicate(idx: Dict[str, List[Dict[str, Any]]], case: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Same title; when the incoming case has an id it must equal the existing 'Original ID',
    or the existing case has none (created elsewhere). Each existing case matches only once."""
    cands = [x for x in idx.get(norm(case["title"]), []) if not x["used"]]
    sid = str(case.get("source_id") or "")
    pick = None
    if sid:
        pick = next((x for x in cands if x["orig"] == sid), None) or next((x for x in cands if not x["orig"]), None)
    elif cands:
        pick = cands[0]
    if pick:
        pick["used"] = True
    return pick


class DuplicateHandling:
    """Finds the case already in Qase for an incoming case and applies the --on-duplicate policy.
    Only suites that existed before this run are searched; offline (no client) nothing is found."""

    def __init__(self, client: Optional[QaseClient], code: str, pre_existing: Set[Tuple[str, ...]],
                 on_duplicate: str):
        self._client = client
        self._code = code
        self._pre_existing = pre_existing
        self._on_duplicate = on_duplicate
        self._index: Dict[int, Dict[str, List[Dict[str, Any]]]] = {}

    def decide(self, case: Dict[str, Any], path: Tuple[str, ...], suite_id: Optional[int]) -> Tuple[str, Optional[int]]:
        """('create', None), or ('skip' | 'update', existing case id); 'update' means replace."""
        dup = self._find(case, path, suite_id)
        if dup is None:
            return "create", None
        return ("skip" if self._on_duplicate == "skip" else "update"), dup["id"]

    def _find(self, case: Dict[str, Any], path: Tuple[str, ...], suite_id: Optional[int]) -> Optional[Dict[str, Any]]:
        if self._client is None or not suite_id or (path and path not in self._pre_existing):
            return None
        if suite_id not in self._index:
            self._index[suite_id] = index_existing(self._client, self._code, suite_id)
        return find_duplicate(self._index[suite_id], case)


# --------------------------------------------------------------------------
# Bulk sending with isolation of bad rows
# --------------------------------------------------------------------------

def send_batch(client: QaseClient, code: str, items: List[Tuple[str, Dict[str, Any]]],
               done: Dict[str, int], failed: List[Dict[str, Any]], notes: List[str]) -> None:
    """items = [(ref, payload)]. Splits on 413, falls back to one-by-one on other 4xx."""
    if not items:
        return
    try:
        ids = client.create_cases_bulk(code, [p for _, p in items])
    except QaseError as exc:
        if exc.status == 413 and len(items) > 1:
            mid = len(items) // 2
            send_batch(client, code, items[:mid], done, failed, notes)
            send_batch(client, code, items[mid:], done, failed, notes)
            return
        if 400 <= exc.status < 500 and len(items) > 1 and exc.status not in (401, 403, 404):
            for it in items:                               # isolate the offending case(s)
                send_batch(client, code, [it], done, failed, notes)
            return
        for ref, payload in items:
            failed.append({"ref": ref, "title": payload["title"], "error": str(exc)})
        if exc.status in (401, 403, 404):
            raise
        return
    if len(ids) == len(items):
        for (ref, _), qid in zip(items, ids):              # assumes ids come back in request order
            done[ref] = qid
    else:
        notes.append(f"bulk returned {len(ids)} ids for {len(items)} cases; ids not recorded for that batch")
        for ref, _ in items:
            done[ref] = -1


# --------------------------------------------------------------------------
# Load and resolve
# --------------------------------------------------------------------------

def resolve_project_code(value: Optional[str]) -> str:
    try:
        return project_code(value or os.environ.get("QASE_PROJECT_CODE", ""))
    except QaseError as exc:
        raise SystemExit(f"Project code missing or invalid: {exc}")


def run_mode(apply: bool, check: bool) -> str:
    if apply:
        return "APPLY"
    return "CHECK" if check else "DRY-RUN"


def load_input(source: Path, only: Optional[str]) -> Tuple[List[Dict[str, Any]], List[str], List[str]]:
    """(cases, warnings, file names): every case has a title of at most 255 characters."""
    cases, warnings, file_names = load_cases(source, only)
    validate_titles(cases)
    return cases, warnings + shorten_long_titles(cases), file_names


def validate_titles(cases: List[Dict[str, Any]]) -> None:
    if not cases:
        raise SystemExit("No test cases found in the input.")
    bad = [c for c in cases if not c.get("title")]
    if bad:
        raise SystemExit(f"{len(bad)} cases have an empty title, e.g. {bad[0].get('source_ref')}")


def shorten_long_titles(cases: List[Dict[str, Any]]) -> List[str]:
    """Qase titles are limited to 255 characters; the full title moves to the top of the description."""
    warnings: List[str] = []
    for c in cases:
        if len(c["title"]) > MAX_TITLE:
            c["full_title"] = c["title"]
            c["title"] = shorten_title(c["title"])
            warnings.append(f"{c['source_ref']}: title is {len(c['full_title'])} chars (Qase max {MAX_TITLE}); "
                            f"shortened, full title is kept at the top of the description")
    return warnings


def connect(code: str, base_url: Optional[str], mode: str) -> Optional[QaseClient]:
    """Offline for a dry-run; --check and --apply open the project first."""
    if mode == "DRY-RUN":
        return None
    client = QaseClient(base_url=base_url)
    try:
        proj = client.get_project(code)
    except QaseError as exc:
        raise SystemExit(f"Cannot open project '{code}': {exc}")
    print(f"Project OK: {proj.get('title')} ({code})")
    return client


def resolve_fields(client: Optional[QaseClient], cases: List[Dict[str, Any]]
                   ) -> Tuple[Dict[str, Dict[str, int]], Optional[Dict[str, Dict[str, Any]]], List[str]]:
    """(system enum ids, cf_<id> specs, notes) of THIS project; offline the enum ids are the built-in fallback."""
    if client is None:
        enum_ids, notes = merge_with_fallback({}, allow_fallback=True)
        return enum_ids, None, notes
    enum_ids, notes = merge_with_fallback(resolve_enum_ids(client.get_system_fields()), allow_fallback=False)
    return enum_ids, resolve_custom_fields(client, cases), notes


def resolve_case_custom_fields(cases: List[Dict[str, Any]], specs: Optional[Dict[str, Dict[str, Any]]],
                               cf_empty: str) -> Tuple[List[Dict[str, str]], List[str]]:
    """(cf_<id> payload per case, warnings). Every file is validated before anything is written."""
    errors = cf_empty_errors(specs, cf_empty)
    empties: Dict[str, int] = {}
    cf_by_case = [custom_field_payload(c, specs, cf_empty, errors, empties) for c in cases]
    validate_custom_field_values(errors)
    return cf_by_case, empty_value_warnings(specs, empties)


def cf_empty_errors(specs: Optional[Dict[str, Dict[str, Any]]], cf_empty: str) -> List[str]:
    if specs is None or cf_empty == "omit":
        return []
    return [f"--cf-empty '{cf_empty}' is not an option of '{sp['title']}' (allowed: {', '.join(sp['labels'])})"
            for sp in specs.values() if sp["options"] is not None and norm(cf_empty) not in sp["options"]]


def validate_custom_field_values(errors: List[str]) -> None:
    if not errors:
        return
    shown = "\n".join("  " + e for e in errors[:40])
    more = f"\n  ... and {len(errors) - 40} more" if len(errors) > 40 else ""
    raise SystemExit(f"{len(errors)} invalid custom field value(s); nothing was sent:\n{shown}{more}")


def empty_value_warnings(specs: Optional[Dict[str, Dict[str, Any]]], empties: Dict[str, int]) -> List[str]:
    if not specs:
        return []
    warnings: List[str] = []
    for fid, n in empties.items():
        sp = specs[fid]
        msg = f"cf_{fid} '{sp['title']}': {n} case(s) have an empty value and will be left unset ('Empty value')"
        if sp["required"]:
            msg += "; the field is REQUIRED in Qase, so these may be rejected (use --cf-empty \"<option>\")"
        warnings.append(msg)
    return warnings


# --------------------------------------------------------------------------
# Plan
# --------------------------------------------------------------------------

@dataclass
class ImportPlan:
    """What the import will do. `items` has one entry per case: case, payload, action (create /
    update = replace / skip), existing_id, file, path."""
    code: str
    mode: str
    on_duplicate: str
    file_names: List[str]
    suites: SuiteLayout
    items: List[Dict[str, Any]]
    warnings: List[str]

    def rows_of(self, file_name: str) -> List[Dict[str, Any]]:
        return [p for p in self.items if p["file"] == file_name]

    def count(self, action: str) -> int:
        return sum(1 for p in self.items if p["action"] == action)


def plan_cases(cases: List[Dict[str, Any]], cf_by_case: List[Dict[str, str]], suites: SuiteLayout,
               rules: PayloadRules, duplicates: DuplicateHandling) -> Tuple[List[Dict[str, Any]], List[str]]:
    """(plan items, payload warnings)."""
    warnings: List[str] = []
    items: List[Dict[str, Any]] = []
    for c, cf in zip(cases, cf_by_case):
        path = tuple(c.get("suite_path") or [])
        sid = suites.suite_for(path)
        payload = build_payload(c, rules, sid, cf, warnings)
        action, existing_id = duplicates.decide(c, path, sid)
        items.append({"case": c, "payload": payload, "action": action, "existing_id": existing_id,
                      "file": c["source_file"], "path": path})
    return items, warnings


def save_check_plan(plan: ImportPlan, path: Path) -> None:
    qc.write_json(path, {"project": plan.code, "on_duplicate": plan.on_duplicate, "cases": [
        {"file": p["file"], "source_id": p["case"].get("source_id"), "title": p["case"]["title"],
         "suite": " > ".join(p["path"]), "action": {"update": "replace"}.get(p["action"], p["action"]),
         "existing": f"{plan.code}-{p['existing_id']}" if p["existing_id"] else None}
        for p in plan.items]})


# --------------------------------------------------------------------------
# Report the plan
# --------------------------------------------------------------------------

def report_plan(plan: ImportPlan, plan_file: Path) -> None:
    report_plan_totals(plan)
    report_duplicates(plan, plan_file)
    report_warnings(plan.warnings)


def report_plan_totals(plan: ImportPlan) -> None:
    print(f"[{plan.mode}] {len(plan.file_names)} file(s), {len(plan.items)} cases; suites: {plan.suites.reused} "
          f"existing, {plan.suites.created} {'created' if plan.mode == 'APPLY' else 'to create'}; "
          f"on duplicate: {plan.on_duplicate}.")
    if plan.mode == "DRY-RUN":
        print("Duplicates are looked up in Qase with --check or --apply (this dry-run is offline).")
    else:
        print(f"Plan: create {plan.count('create')}, replace {plan.count('update')}, "
              f"skip (already in Qase) {plan.count('skip')}.")
    for name in plan.file_names:
        print(file_plan_line(name, plan.rows_of(name), plan.mode))


def file_plan_line(name: str, rows: List[Dict[str, Any]], mode: str) -> str:
    where = " > ".join(rows[0]["path"]) if rows and rows[0]["path"] else "(root)"
    if mode == "DRY-RUN":
        detail = f"{len(rows)} cases"
    else:
        detail = (f"create {sum(r['action'] == 'create' for r in rows)}, "
                  f"replace {sum(r['action'] == 'update' for r in rows)}, skip {sum(r['action'] == 'skip' for r in rows)}")
    return f"  {name[:48]:<48} -> {where[:60]:<60} {detail}"


def report_duplicates(plan: ImportPlan, plan_file: Path) -> None:
    dups = [p for p in plan.items if p["action"] in ("skip", "update")]
    for p in dups[:30]:
        verb = "skip" if p["action"] == "skip" else "replace"
        print(f"  {verb}: '{p['case']['title'][:70]}' ({p['file']} {p['case'].get('source_id') or ''}".rstrip()
              + f") = existing {plan.code}-{p['existing_id']}")
    if len(dups) > 30:
        print(f"  ... and {len(dups) - 30} more already in Qase: every one is listed in {plan_file}")


def report_warnings(warnings: List[str]) -> None:
    unique = list(dict.fromkeys(warnings))
    for w in unique[:20]:
        print("WARNING:", w)
    if len(unique) > 20:
        print(f"WARNING: ... and {len(unique) - 20} more warnings (all in the report)")


def report_dry_run(plan: ImportPlan) -> None:
    if plan.items:
        sample = next((p for p in plan.items if p["action"] != "skip"), plan.items[0])
        print("Sample payload:\n" + json.dumps(sample["payload"], ensure_ascii=False, indent=2))
    print("Nothing was written to Qase. Re-run with --apply to import.")


# --------------------------------------------------------------------------
# Apply
# --------------------------------------------------------------------------

@dataclass
class ApplyOutcome:
    done: Dict[str, int] = field(default_factory=dict)            # source_ref -> new case id (-1: id unknown)
    failed: List[Dict[str, Any]] = field(default_factory=list)
    updated: int = 0
    per_file: Dict[str, Dict[str, int]] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)
    stop_example: Optional[Dict[str, Any]] = None                # payload shown when the run stopped early


def apply_plan(client: QaseClient, plan: ImportPlan, batch_size: int) -> ApplyOutcome:
    """File by file; stops when the first cases all fail, because that failure is systematic."""
    outcome = ApplyOutcome()
    for name in plan.file_names:
        rows = plan.rows_of(name)
        before = len(outcome.failed)
        stat = apply_file(client, plan.code, rows, max(1, batch_size), outcome)
        outcome.per_file[name] = stat
        report_file_result(name, stat, outcome.failed[before:])
        if is_systematic_failure(outcome):
            outcome.stop_example = next((r for r in rows if r["action"] == "create"), rows[0])["payload"]
            return outcome
    return outcome


def apply_file(client: QaseClient, code: str, rows: List[Dict[str, Any]], batch_size: int,
               outcome: ApplyOutcome) -> Dict[str, int]:
    """Create, replace and skip the cases of one file; returns that file's counts."""
    before = len(outcome.failed)
    creates = [(r["case"]["source_ref"], r["payload"]) for r in rows if r["action"] == "create"]
    for i in range(0, len(creates), batch_size):
        send_batch(client, code, creates[i:i + batch_size], outcome.done, outcome.failed, outcome.notes)
    replaced = replace_cases(client, code, [r for r in rows if r["action"] == "update"], outcome.failed)
    outcome.updated += replaced
    return {"created": sum(1 for ref, _ in creates if ref in outcome.done), "updated": replaced,
            "skipped": sum(1 for r in rows if r["action"] == "skip"), "failed": len(outcome.failed) - before}


def replace_cases(client: QaseClient, code: str, rows: List[Dict[str, Any]], failed: List[Dict[str, Any]]) -> int:
    replaced = 0
    for r in rows:
        try:
            client.update_case(code, r["existing_id"], r["payload"])
            replaced += 1
        except QaseError as exc:
            if exc.status in (401, 403, 404):
                raise
            failed.append({"ref": r["case"]["source_ref"], "title": r["case"]["title"], "error": str(exc)})
    return replaced


def is_systematic_failure(outcome: ApplyOutcome) -> bool:
    return not outcome.done and outcome.updated == 0 and len(outcome.failed) >= ABORT_AFTER_FAILURES


def report_file_result(name: str, stat: Dict[str, int], new_failures: List[Dict[str, Any]]) -> None:
    print(f"  {name[:48]:<48} created {stat['created']}, updated {stat['updated']}, "
          f"skipped {stat['skipped']}, failed {stat['failed']}")
    for err in list(dict.fromkeys(f["error"] for f in new_failures))[:3]:   # WHY, once per distinct reason
        print(f"    reason: {err[:400]}")


# --------------------------------------------------------------------------
# Report the result
# --------------------------------------------------------------------------

def report_stopped_early(plan: ImportPlan, outcome: ApplyOutcome, report_path: Path) -> None:
    print(f"\nSTOPPED EARLY: the first {len(outcome.failed)} cases all failed and nothing was created, so the "
          f"problem is systematic (not one bad row). Not sending the remaining files.\n"
          f"Fix the reason above, then re-run the same command: suites that were already created are "
          f"reused and nothing is duplicated. Example request body of the first failed case:")
    print(json.dumps(outcome.stop_example, ensure_ascii=False, indent=2)[:3000])
    qc.write_json(report_path, {"project": plan.code, "stopped_early": True, "failed": outcome.failed[:50],
                                "example_payload": outcome.stop_example})


def report_import(plan: ImportPlan, outcome: ApplyOutcome, report_path: Path) -> None:
    case_results = build_case_results(plan, outcome)
    qc.write_json(report_path, build_import_report(plan, outcome, case_results))
    print(f"Done. Created {len(outcome.done)}, updated {outcome.updated}, skipped {plan.count('skip')}, "
          f"failed {len(outcome.failed)}. Report: {report_path}")
    for c in case_results[:30]:
        print(f"  {c['action']:<8} {c['qase_id'] or '-':<12} {c['file']} {c['source_id'] or ''}  {c['title'][:60]}")
    if len(case_results) > 30:
        print(f"  ... {len(case_results) - 30} more case lines in the report")
    for f in outcome.failed[:10]:
        print("FAILED:", f["title"], "-", f["error"])


def build_case_results(plan: ImportPlan, outcome: ApplyOutcome) -> List[Dict[str, Any]]:
    failed_refs = {f.get("ref") for f in outcome.failed}
    results: List[Dict[str, Any]] = []
    for r in plan.items:
        ref = r["case"]["source_ref"]
        if r["action"] == "create":
            action, qase_id = ("created", outcome.done[ref]) if ref in outcome.done else ("failed", None)
        else:
            action = "skipped" if r["action"] == "skip" else ("failed" if ref in failed_refs else "replaced")
            qase_id = r["existing_id"]
        results.append({"file": r["file"], "source_id": r["case"].get("source_id"), "title": r["case"]["title"],
                        "suite": " > ".join(r["path"]), "action": action,
                        "qase_id": f"{plan.code}-{qase_id}" if qase_id and qase_id > 0 else None})
    return results


def build_import_report(plan: ImportPlan, outcome: ApplyOutcome, case_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"project": plan.code, "on_duplicate": plan.on_duplicate, "created": len(outcome.done),
            "updated": outcome.updated, "skipped": plan.count("skip"), "failed": outcome.failed,
            "files": outcome.per_file, "suites_created": plan.suites.created, "suites_reused": plan.suites.reused,
            "warnings": list(dict.fromkeys(plan.warnings + outcome.notes)), "cases": case_results}


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def parse_args(argv: Optional[List[str]]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path, help="folder of CSVs, one .csv, or qase-cases.json")
    ap.add_argument("--project", help="Qase project code or project URL (or QASE_PROJECT_CODE)")
    ap.add_argument("--apply", action="store_true", help="actually create/update suites and cases in Qase")
    ap.add_argument("--check", action="store_true", help="dry-run plus read-only API calls (project, fields, suites, duplicates)")
    ap.add_argument("--on-duplicate", choices=["skip", "replace", "update"], default="skip",
                    help="case already in the target suite: skip it and keep the existing values (default) "
                         "or replace it with the values from the file. 'update' is an old name for 'replace'")
    ap.add_argument("--parent-suite-id", type=int, help="put every top-level suite under this existing suite")
    ap.add_argument("--cf-empty", default="omit", metavar="omit|LABEL",
                    help="value for an empty select-type cf_<id> cell: 'omit' = leave unset / 'Empty value' (default) or an option label")
    ap.add_argument("--send-status", action="store_true",
                    help="also send the case status (off by default: workspaces with custom statuses reject the default ids)")
    ap.add_argument("--no-id-in-description", action="store_true",
                    help="do not write 'Original ID: <id>' on top of the description (disables id-based duplicate matching)")
    ap.add_argument("--only", help="only files whose name contains this text (folder input)")
    ap.add_argument("--batch-size", type=int, default=50, help="cases per bulk request (default 50)")
    ap.add_argument("--report", type=Path, default=Path("out/import-report.json"))
    ap.add_argument("--env-file", type=Path, help="path of a .env file (default ./.env)")
    ap.add_argument("--base-url", help="override API base url (https only)")
    args = ap.parse_args(argv)
    if args.on_duplicate == "update":
        args.on_duplicate = "replace"
    return args


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    load_dotenv(args.env_file)
    code = resolve_project_code(args.project)
    mode = run_mode(args.apply, args.check)
    cases, load_warnings, file_names = load_input(args.source, args.only)
    client = connect(code, args.base_url, mode)
    enum_ids, specs, field_notes = resolve_fields(client, cases)
    cf_by_case, cf_warnings = resolve_case_custom_fields(cases, specs, args.cf_empty)
    suites = ensure_suites(client, code, suite_paths(cases), args.parent_suite_id, args.apply)
    rules = PayloadRules(enum_ids, args.send_status, not args.no_id_in_description)
    duplicates = DuplicateHandling(client, code, suites.pre_existing, args.on_duplicate)
    items, payload_warnings = plan_cases(cases, cf_by_case, suites, rules, duplicates)
    plan = ImportPlan(code, mode, args.on_duplicate, file_names, suites, items,
                      load_warnings + field_notes + cf_warnings + payload_warnings)
    plan_file = args.report.parent / "import-plan.json"
    report_plan(plan, plan_file)
    if args.check:
        save_check_plan(plan, plan_file)
    if mode != "APPLY":
        report_dry_run(plan)
        return 0
    outcome = apply_plan(client, plan, args.batch_size)
    if outcome.stop_example is not None:
        report_stopped_early(plan, outcome, args.report)
        return 1
    report_import(plan, outcome, args.report)
    return 1 if outcome.failed else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except QaseError as exc:
        raise SystemExit(f"Qase API error: {exc}")
