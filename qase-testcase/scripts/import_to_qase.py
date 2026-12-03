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
        an id column) is REPLACED with the file's values by default (--on-duplicate replace);
        --on-duplicate skip leaves the existing case untouched.

Environment (or a .env file in the current directory):
  QASE_API_TOKEN     API token  (never pass it on the command line, never commit it)
  QASE_PROJECT_CODE  optional default for --project
  QASE_API_BASE      optional, default https://api.qase.io/v1

Examples
  python import_to_qase.py ./testcases --project https://app.qase.io/project/MAP            # dry-run
  python import_to_qase.py ./testcases --project MAP --check                                # + read-only plan
  python import_to_qase.py ./testcases --project MAP --apply                                # create; replace existing (default)
  python import_to_qase.py ./testcases --project MAP --apply --on-duplicate skip            # create; keep existing as is
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qase_common as qc  # noqa: E402
from qase_api import QaseClient, QaseError, project_code  # noqa: E402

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

def build_payload(c: Dict[str, Any], enum_ids: Dict[str, Dict[str, int]], suite_id: Optional[int],
                  cf: Dict[str, str], warnings: List[str], send_status: bool, id_in_description: bool) -> Dict[str, Any]:
    p: Dict[str, Any] = {"title": c["title"]}
    desc = qc.clean(c.get("description"))
    if c.get("full_title"):
        desc = f"Full title: {c['full_title']}" + (f"\n{desc}" if desc else "")
    if id_in_description and c.get("source_id"):
        desc = f"Original ID: {c['source_id']}" + (f"\n{desc}" if desc else "")
    if desc:
        p["description"] = desc
    for f in ("preconditions", "postconditions"):
        if c.get(f):
            p[f] = c[f]
    for f in ENUM_FIELDS:
        if f == "status" and not send_status:
            continue                                       # workspaces with custom statuses reject the default ids
        label = c.get(f)
        if not label:
            continue
        ident = enum_ids[f].get(_key(label))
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


def ensure_suites(client: Optional[QaseClient], code: str, paths: List[Tuple[str, ...]],
                  root_id: Optional[int], apply: bool
                  ) -> Tuple[Dict[Tuple[str, ...], Optional[int]], set, int, int]:
    """Return (path -> suite id, set of paths that already existed, reused_count, created_count)."""
    existing: Dict[Tuple[int, str], int] = {}
    if client is not None:
        for s in client.list_suites(code):
            existing[(int(s.get("parent_id") or 0), _key(s["title"]))] = int(s["id"])
    ids: Dict[Tuple[str, ...], Optional[int]] = {}
    pre_existing: set = set()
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
    return ids, pre_existing, reused, created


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
# CLI
# --------------------------------------------------------------------------

def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path, help="folder of CSVs, one .csv, or qase-cases.json")
    ap.add_argument("--project", help="Qase project code or project URL (or QASE_PROJECT_CODE)")
    ap.add_argument("--apply", action="store_true", help="actually create/update suites and cases in Qase")
    ap.add_argument("--check", action="store_true", help="dry-run plus read-only API calls (project, fields, suites, duplicates)")
    ap.add_argument("--on-duplicate", choices=["replace", "skip", "update"], default="replace",
                    help="case already in the target suite: replace it with the values from the file (default) "
                         "or skip it and keep the existing values. 'update' is an old name for 'replace'")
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
    ap.add_argument("--base-url", help="override API base url")
    args = ap.parse_args(argv)

    qc.load_dotenv(args.env_file)
    if args.on_duplicate == "update":
        args.on_duplicate = "replace"
    try:
        code = project_code(args.project or os.environ.get("QASE_PROJECT_CODE", ""))
    except QaseError as exc:
        raise SystemExit(f"Project code missing or invalid: {exc}")

    # ---- load -----------------------------------------------------------
    cases, warnings, file_names = load_cases(args.source, args.only)
    if not cases:
        raise SystemExit("No test cases found in the input.")
    bad = [c for c in cases if not c.get("title")]
    if bad:
        raise SystemExit(f"{len(bad)} cases have an empty title, e.g. {bad[0].get('source_ref')}")
    for c in cases:                                        # Qase titles are limited to 255 characters
        if len(c["title"]) > MAX_TITLE:
            c["full_title"] = c["title"]
            c["title"] = shorten_title(c["title"])
            warnings.append(f"{c['source_ref']}: title is {len(c['full_title'])} chars (Qase max {MAX_TITLE}); "
                            f"shortened, full title is kept at the top of the description")
    id_in_desc = not args.no_id_in_description

    # ---- connect when needed -------------------------------------------
    client: Optional[QaseClient] = None
    specs: Optional[Dict[str, Dict[str, Any]]] = None
    resolved: Dict[str, Dict[str, int]] = {}
    if args.apply or args.check:
        client = QaseClient(base_url=args.base_url)
        try:
            proj = client.get_project(code)
            print(f"Project OK: {proj.get('title')} ({code})")
        except QaseError as exc:
            raise SystemExit(f"Cannot open project '{code}': {exc}")
        resolved = resolve_enum_ids(client.get_system_fields())
        specs = resolve_custom_fields(client, cases)
    enum_ids, notes = merge_with_fallback(resolved, allow_fallback=client is None)
    warnings += notes

    # ---- preflight: every file is validated before anything is written --------
    cf_errors: List[str] = []
    empties: Dict[str, int] = {}
    cf_by_case: List[Dict[str, str]] = []
    if specs is not None and args.cf_empty != "omit":
        for fid, sp in specs.items():
            if sp["options"] is not None and norm(args.cf_empty) not in sp["options"]:
                cf_errors.append(f"--cf-empty '{args.cf_empty}' is not an option of '{sp['title']}' "
                                 f"(allowed: {', '.join(sp['labels'])})")
    for c in cases:
        cf_by_case.append(custom_field_payload(c, specs, args.cf_empty, cf_errors, empties))
    if cf_errors:
        shown = "\n".join("  " + e for e in cf_errors[:40])
        more = f"\n  ... and {len(cf_errors) - 40} more" if len(cf_errors) > 40 else ""
        raise SystemExit(f"{len(cf_errors)} invalid custom field value(s); nothing was sent:\n{shown}{more}")
    if specs:
        for fid, n in empties.items():
            sp = specs[fid]
            msg = f"cf_{fid} '{sp['title']}': {n} case(s) have an empty value and will be left unset ('Empty value')"
            if sp["required"]:
                msg += "; the field is REQUIRED in Qase, so these may be rejected (use --cf-empty \"<option>\")"
            warnings.append(msg)

    # ---- suites ---------------------------------------------------------
    paths = suite_paths(cases)
    suite_ids, pre_existing, reused, to_create = ensure_suites(client, code, paths, args.parent_suite_id, args.apply)

    # ---- plan: create / update / skip per case ----------------------------------
    plan: List[Dict[str, Any]] = []
    idx_cache: Dict[int, Dict[str, List[Dict[str, Any]]]] = {}
    for c, cf in zip(cases, cf_by_case):
        path = tuple(c.get("suite_path") or [])
        sid = suite_ids.get(path) if path else args.parent_suite_id
        payload = build_payload(c, enum_ids, sid, cf, warnings, args.send_status, id_in_desc)
        action, existing_id = "create", None
        can_check = client is not None and sid and (not path or path in pre_existing)
        if can_check:
            if sid not in idx_cache:
                idx_cache[sid] = index_existing(client, code, sid)  # type: ignore[arg-type]
            dup = find_duplicate(idx_cache[sid], c)
            if dup:
                existing_id = dup["id"]
                action = "skip" if args.on_duplicate == "skip" else "update"   # 'update' = replace
        plan.append({"case": c, "payload": payload, "action": action, "existing_id": existing_id,
                     "file": c["source_file"], "path": path})

    mode = "APPLY" if args.apply else ("CHECK" if args.check else "DRY-RUN")
    counts = {a: sum(1 for p in plan if p["action"] == a) for a in ("create", "update", "skip")}
    print(f"[{mode}] {len(file_names)} file(s), {len(cases)} cases; suites: {reused} existing, "
          f"{to_create} {'created' if args.apply else 'to create'}; on duplicate: {args.on_duplicate}.")
    if client is None:
        print("Duplicates are looked up in Qase with --check or --apply (this dry-run is offline).")
    else:
        print(f"Plan: create {counts['create']}, replace {counts['update']}, skip (already in Qase) {counts['skip']}.")
    for name in file_names:
        rows = [p for p in plan if p["file"] == name]
        where = " > ".join(rows[0]["path"]) if rows and rows[0]["path"] else "(root)"
        detail = (f"create {sum(r['action']=='create' for r in rows)}, replace {sum(r['action']=='update' for r in rows)}, "
                  f"skip {sum(r['action']=='skip' for r in rows)}") if client is not None else f"{len(rows)} cases"
        print(f"  {name[:48]:<48} -> {where[:60]:<60} {detail}")
    dups = [p for p in plan if p["action"] in ("skip", "update")]
    for p in dups[:30]:
        verb = "skip" if p["action"] == "skip" else "replace"
        print(f"  {verb}: '{p['case']['title'][:70]}' ({p['file']} {p['case'].get('source_id') or ''}".rstrip()
              + f") = existing {code}-{p['existing_id']}")
    if len(dups) > 30:
        print(f"  ... and {len(dups) - 30} more already in Qase: every one is listed in {args.report.parent / 'import-plan.json'}")
    uniq_warnings = list(dict.fromkeys(warnings))
    for w in uniq_warnings[:20]:
        print("WARNING:", w)
    if len(uniq_warnings) > 20:
        print(f"WARNING: ... and {len(uniq_warnings) - 20} more warnings (all in the report)")
    if args.check:
        qc.write_json(args.report.parent / "import-plan.json", {"project": code, "on_duplicate": args.on_duplicate, "cases": [
            {"file": p["file"], "source_id": p["case"].get("source_id"), "title": p["case"]["title"], "suite": " > ".join(p["path"]),
             "action": {"update": "replace"}.get(p["action"], p["action"]), "existing": f"{code}-{p['existing_id']}" if p["existing_id"] else None}
            for p in plan]})
    if not args.apply:
        if plan:
            sample = next((p for p in plan if p["action"] != "skip"), plan[0])
            print("Sample payload:\n" + json.dumps(sample["payload"], ensure_ascii=False, indent=2))
        print("Nothing was written to Qase. Re-run with --apply to import.")
        return 0

    # ---- apply ----------------------------------------------------------
    assert client is not None
    done: Dict[str, int] = {}
    failed: List[Dict[str, Any]] = []
    updated = 0
    per_file: Dict[str, Dict[str, int]] = {}
    size = max(1, args.batch_size)
    for name in file_names:
        rows = [p for p in plan if p["file"] == name]
        stat = {"created": 0, "updated": 0, "skipped": 0, "failed": 0}
        creates = [(r["case"]["source_ref"], r["payload"]) for r in rows if r["action"] == "create"]
        before_failed = len(failed)
        for i in range(0, len(creates), size):
            send_batch(client, code, creates[i:i + size], done, failed, notes)
        stat["created"] = sum(1 for ref, _ in creates if ref in done)
        for r in rows:
            if r["action"] == "update":
                try:
                    client.update_case(code, r["existing_id"], r["payload"])
                    stat["updated"] += 1
                    updated += 1
                except QaseError as exc:
                    if exc.status in (401, 403, 404):
                        raise
                    failed.append({"ref": r["case"]["source_ref"], "title": r["case"]["title"], "error": str(exc)})
            elif r["action"] == "skip":
                stat["skipped"] += 1
        stat["failed"] = len(failed) - before_failed
        per_file[name] = stat
        print(f"  {name[:48]:<48} created {stat['created']}, updated {stat['updated']}, "
              f"skipped {stat['skipped']}, failed {stat['failed']}")
        if stat["failed"]:                                 # show WHY right away, once per distinct reason
            for err in list(dict.fromkeys(f["error"] for f in failed[before_failed:]))[:3]:
                print(f"    reason: {err[:400]}")
        if not done and updated == 0 and len(failed) >= ABORT_AFTER_FAILURES:
            print(f"\nSTOPPED EARLY: the first {len(failed)} cases all failed and nothing was created, so the "
                  f"problem is systematic (not one bad row). Not sending the remaining files.\n"
                  f"Fix the reason above, then re-run the same command: suites that were already created are "
                  f"reused and nothing is duplicated. Example request body of the first failed case:")
            first = next(r for r in rows if r["action"] == "create")
            print(json.dumps(first["payload"], ensure_ascii=False, indent=2)[:3000])
            qc.write_json(args.report, {"project": code, "stopped_early": True, "failed": failed[:50],
                                        "example_payload": first["payload"]})
            return 1

    failed_refs = {f.get("ref") for f in failed}
    per_case = []
    for r in plan:
        ref = r["case"]["source_ref"]
        if r["action"] == "create":
            action, qase_id = ("created", done[ref]) if ref in done else ("failed", None)
        else:
            action = "skipped" if r["action"] == "skip" else ("failed" if ref in failed_refs else "replaced")
            qase_id = r["existing_id"]
        per_case.append({"file": r["file"], "source_id": r["case"].get("source_id"), "title": r["case"]["title"],
                         "suite": " > ".join(r["path"]), "action": action,
                         "qase_id": f"{code}-{qase_id}" if qase_id and qase_id > 0 else None})
    report = {"project": code, "on_duplicate": args.on_duplicate, "created": len(done), "updated": updated,
              "skipped": counts["skip"], "failed": failed, "files": per_file,
              "suites_created": to_create, "suites_reused": reused,
              "warnings": list(dict.fromkeys(warnings + notes)), "cases": per_case}
    qc.write_json(args.report, report)
    print(f"Done. Created {len(done)}, updated {updated}, skipped {counts['skip']}, failed {len(failed)}. "
          f"Report: {args.report}")
    for c in per_case[:30]:
        print(f"  {c['action']:<8} {c['qase_id'] or '-':<12} {c['file']} {c['source_id'] or ''}  {c['title'][:60]}")
    if len(per_case) > 30:
        print(f"  ... {len(per_case) - 30} more case lines in the report")
    for f in failed[:10]:
        print("FAILED:", f["title"], "-", f["error"])
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except QaseError as exc:
        raise SystemExit(f"Qase API error: {exc}")
