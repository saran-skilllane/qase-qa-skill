#!/usr/bin/env python3
"""Replace the 'TC ID' column of a test-result sheet with the ID of the matching test case in Qase.

Why: a result sheet usually carries the author's own ids (001, TC_013 ...). Those repeat across suites,
so they cannot identify a case. Qase gives every case an id (shown as MAP-123 in the UI, 123 in the API).
This script looks the cases up in Qase (READ-ONLY calls) and writes that id into the sheet.

Matching (inside the suite named in the sheet's 'Qase suite' column, first two levels):
  1. same title (and same 'Original ID' / id digits when several cases share the title)
  2. otherwise the same 'Original ID' digits AND a clearly similar title (>= 85%)
  3. otherwise the same first 60 characters of the title (Qase shortens titles above 255 characters)
Rows that cannot be matched keep their old value and are listed in the report.

Safety: dry-run by default. --write saves a backup copy beside the sheet, rewrites only the TC ID column
(everything else byte-for-byte the same) and writes a match report. Qase is never modified.

Usage
  python map_sheet_ids_to_qase.py /path/3_links_by_suite.csv --project https://app.qase.io/project/MAP
  python map_sheet_ids_to_qase.py /path/3_links_by_suite.csv --project MAP --write
  --id-format code   -> MAP-123 (default, what the Qase UI shows)      --id-format number -> 123
Token: QASE_API_TOKEN from the environment or a .env file in the current directory (see --env-file).
"""
from __future__ import annotations

import argparse
import collections
import csv
import difflib
import io
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qase_common as qc  # noqa: E402
from qase_api import QaseClient, QaseError, project_code  # noqa: E402

ORIGINAL_ID = re.compile(r"^\s*Original ID:\s*(\S+)", re.IGNORECASE | re.MULTILINE)
SIMILAR = 0.85                      # title similarity needed when only the id matches
FULL_TITLE = re.compile(r"^\s*Full title:\s*(.+)$", re.IGNORECASE | re.MULTILINE)


def norm(s: Any) -> str:
    return " ".join(str(s or "").split()).casefold()


def digits(s: str) -> str:
    m = re.findall(r"\d+", s or "")
    return (m[-1].lstrip("0") or "0") if m else ""


def suite_index(suites: List[Dict[str, Any]]) -> Dict[Tuple[str, ...], int]:
    by_id = {int(s["id"]): s for s in suites}
    out: Dict[Tuple[str, ...], int] = {}
    for sid, s in by_id.items():
        path: List[str] = []
        cur: Optional[Dict[str, Any]] = s
        while cur is not None:
            path.append(norm(cur["title"]))
            cur = by_id.get(int(cur["parent_id"])) if cur.get("parent_id") else None
        out.setdefault(tuple(reversed(path)), sid)
    return out


def load_cases(client: QaseClient, code: str, suite_id: int) -> List[Dict[str, Any]]:
    out = []
    for e in client.list_cases(code, suite_id):
        if e.get("suite_id") not in (None, suite_id):
            continue
        desc = e.get("description") or ""
        m, f = ORIGINAL_ID.search(desc), FULL_TITLE.search(desc)
        out.append({"id": int(e["id"]), "title": norm(e.get("title")), "full": norm(f.group(1)) if f else "",
                    "orig": m.group(1) if m else "", "used": False})
    return sorted(out, key=lambda c: c["id"])


def same_title(c: Dict[str, Any], title: str) -> bool:
    """Equal titles, or a title that Qase shortened (ends with an ellipsis) is the start of the sheet's title."""
    if title in (c["title"], c["full"]):
        return True
    t = c["title"]
    return t.endswith("\u2026") and len(t) > 100 and title.startswith(t[:-1].rstrip())


def pick_case(cands: List[Dict[str, Any]], title: str, sheet_id: str) -> Tuple[Optional[Dict[str, Any]], str]:
    d = digits(sheet_id)
    exact = [c for c in cands if same_title(c, title)]
    if exact:
        free = [c for c in exact if not c["used"]] or exact
        same_id = [c for c in free if digits(c["orig"]) == d]
        if len(exact) == 1:
            return exact[0], "title"
        if same_id:
            return same_id[0], "title+id"
        return free[0], "title (several cases with this title)"
    by_id = [c for c in cands if c["orig"] and digits(c["orig"]) == d]
    # An id alone is not proof (ids repeat across files), so it must come with a clearly similar title.
    similar = [c for c in by_id if difflib.SequenceMatcher(None, c["title"], title).ratio() >= SIMILAR]
    if len(similar) == 1:
        return similar[0], "id + similar title"
    pre = [c for c in cands if c["title"][:60] == title[:60] or (c["full"] and c["full"][:60] == title[:60])]
    if len(pre) == 1:
        return pre[0], "title prefix"
    return None, "UNMATCHED"


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet", type=Path, help="the result sheet (.csv with columns 'Qase suite', 'TC ID', 'Test title')")
    ap.add_argument("--project", help="Qase project code or URL (or QASE_PROJECT_CODE)")
    ap.add_argument("--write", action="store_true", help="rewrite the TC ID column (a backup copy is made first)")
    ap.add_argument("--id-format", choices=["code", "number"], default="code")
    ap.add_argument("--env-file", type=Path)
    ap.add_argument("--base-url")
    args = ap.parse_args(argv)

    qc.load_dotenv(args.env_file)
    import os
    try:
        code = project_code(args.project or os.environ.get("QASE_PROJECT_CODE", ""))
    except QaseError as exc:
        raise SystemExit(f"Project code missing or invalid: {exc}")

    raw = args.sheet.read_bytes()
    bom, text = raw.startswith(b"\xef\xbb\xbf"), raw.decode("utf-8-sig")
    crlf = "\r\n" in text
    rows = list(csv.reader(io.StringIO(text, newline="")))
    head = rows[0]
    for need in ("Qase suite", "TC ID", "Test title"):
        if need not in head:
            raise SystemExit(f"Column '{need}' not found. Columns: {head}")
    iS, iI, iT = head.index("Qase suite"), head.index("TC ID"), head.index("Test title")

    client = QaseClient(base_url=args.base_url)
    print(f"Project OK: {client.get_project(code).get('title')} ({code})  [read-only]")
    suites = suite_index(client.list_suites(code))
    cache: Dict[int, List[Dict[str, Any]]] = {}

    stats: collections.Counter = collections.Counter()
    report: List[List[str]] = []
    seen: Dict[int, int] = {}
    for n, r in enumerate(rows[1:], start=2):
        parts = [norm(p) for p in r[iS].split(" > ")][:2]
        sid = suites.get(tuple(parts))
        how, new = "UNMATCHED", ""
        if sid is None:
            how = "UNMATCHED (suite not found in Qase)"
        else:
            if sid not in cache:
                cache[sid] = load_cases(client, code, sid)
            case, how = pick_case(cache[sid], norm(r[iT]), r[iI])
            if case:
                case["used"] = True
                new = f"{code}-{case['id']}" if args.id_format == "code" else str(case["id"])
                seen[case["id"]] = seen.get(case["id"], 0) + 1
        stats[how.split(" (")[0] if how.startswith("UNMATCHED") else how] += 1
        report.append([str(n), r[iS], r[iI], new, how, r[iT][:80]])
        if new:
            r[iI] = new

    print("Result:", dict(stats))
    shared = [k for k, v in seen.items() if v > 1]
    if shared:
        print(f"WARNING: {len(shared)} Qase case(s) were matched by more than one sheet row (e.g. id {shared[0]}). "
              f"Check the report.")
    bad = [x for x in report if x[4] not in ("title", "title+id")]   # everything that is not a clean match
    print(f"Rows to look at: {len(bad)}")
    for x in bad[:30]:
        print(f"  row {x[0]} | {x[1][-35:]} | old {x[2]} -> {x[3] or '(unchanged)'} | {x[4]} | {x[5]}")
    if not args.write:
        print("Dry-run: nothing was written. Re-run with --write to update the sheet.")
        return 0

    backup = args.sheet.with_name(args.sheet.stem + ".backup_before_qase_id.csv")
    if backup.exists():
        raise SystemExit(f"{backup.name} already exists; move it away first so no backup is overwritten.")
    shutil.copy2(args.sheet, backup)
    out = io.StringIO(newline="")
    csv.writer(out, lineterminator="\r\n" if crlf else "\n").writerows(rows)
    args.sheet.write_bytes((("﻿" if bom else "") + out.getvalue()).encode("utf-8"))
    rep = args.sheet.with_name(args.sheet.stem + ".qase_id_report.csv")
    with rep.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sheet row", "Qase suite", "old TC ID", "new TC ID", "match", "title"])
        w.writerows(report)
    print(f"WRITTEN. Backup: {backup.name}   Report: {rep.name}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except QaseError as exc:
        raise SystemExit(f"Qase API error: {exc}")
