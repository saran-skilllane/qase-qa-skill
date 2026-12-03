#!/usr/bin/env python3
"""Convert QA test cases from Excel / Google-Sheet CSV into Qase formats.

Outputs (written to --out-dir):
  qase-cases.json        canonical format, the input of import_to_qase.py (recommended path)
  qase-import.csv        Qase CSV (suite rows + test rows) for the UI importer
  conversion-report.json warnings, errors, unmapped columns, counts

Examples
  python convert_to_qase.py sheet.xlsx --out-dir out
  python convert_to_qase.py export.csv --mapping mapping.json --out-dir out
  python convert_to_qase.py sheet.xlsx --sheet "Login" --csv-version v2 --header-from qase-export.csv
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qase_common as qc  # noqa: E402

MAX_TITLE = 255


# --------------------------------------------------------------------------
# Reading the source table
# --------------------------------------------------------------------------

def read_table(path: Path, sheet: Optional[str]) -> Tuple[List[List[Any]], str]:
    """Return (rows, sheet_name). Rows are lists of raw cell values."""
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xlsm"):
        import openpyxl  # imported lazily so CSV users don't need it
        wb = openpyxl.load_workbook(path, data_only=True)
        if sheet:
            if sheet not in wb.sheetnames:
                raise SystemExit(f"Sheet '{sheet}' not found. Available: {wb.sheetnames}")
            ws = wb[sheet]
        else:
            ws = wb[wb.sheetnames[0]]
        return [list(r) for r in ws.iter_rows(values_only=True)], ws.title
    if suffix in (".csv", ".tsv", ".txt"):
        text = path.read_text(encoding="utf-8-sig")
        try:
            dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel_tab if suffix == ".tsv" else csv.excel
        return [list(r) for r in csv.reader(io.StringIO(text, newline=""), dialect)], path.stem
    raise SystemExit(f"Unsupported file type '{suffix}'. Use .xlsx, .csv or .tsv "
                     "(for a Google Sheet: File > Download > CSV, or read it with the Sheets connector).")


def find_header_row(rows: List[List[Any]], title_alias: Optional[str]) -> int:
    """Index of the header row: first of the top 15 rows that has a 'title' column."""
    wanted = {qc.norm_header(a) for a in qc.COLUMN_ALIASES["title"]}
    if title_alias:
        wanted = {qc.norm_header(title_alias)}
    for i, row in enumerate(rows[:15]):
        if any(qc.norm_header(c) in wanted for c in row if c is not None):
            return i
    return 0


def map_columns(header: List[Any], overrides: Dict[str, str]) -> Tuple[Dict[str, int], List[str]]:
    """canonical field -> column index. Also returns the unmapped header texts."""
    normed = [qc.norm_header(h) for h in header]
    mapping: Dict[str, int] = {}
    for field, aliases in qc.COLUMN_ALIASES.items():
        if field in overrides:
            target = qc.norm_header(overrides[field])
            if target in normed:
                mapping[field] = normed.index(target)
            else:
                raise SystemExit(f"mapping.json: column '{overrides[field]}' for '{field}' "
                                 f"not found in header {[str(h) for h in header if h]}")
            continue
        alias_set = {qc.norm_header(a) for a in aliases}
        for idx, h in enumerate(normed):
            if h in alias_set and idx not in mapping.values():
                mapping[field] = idx
                break
    for idx, h in enumerate(header):                      # cf_<id> columns = Qase custom fields
        m = re.fullmatch(r"cf[_\s]?(\d+)", str(h or "").strip().lower())
        if m and idx not in mapping.values():
            mapping[f"cf_{m.group(1)}"] = idx
    used = set(mapping.values())
    unmapped = [str(h) for i, h in enumerate(header) if h not in (None, "") and i not in used]
    return mapping, unmapped


# --------------------------------------------------------------------------
# Row -> canonical cases
# --------------------------------------------------------------------------

def build_cases(rows: List[List[Any]], header_idx: int, mapping: Dict[str, int],
                cfg: Dict[str, Any], sheet_name: str) -> Tuple[List[Dict[str, Any]], List[str], List[str]]:
    warnings: List[str] = []
    errors: List[str] = []
    defaults = cfg.get("defaults", {})
    value_maps = cfg.get("value_maps", {})
    sep = cfg.get("suite_separator", "/")
    ffill_suite = cfg.get("ffill_suite", True)
    custom_cols = cfg.get("custom_fields", {})          # source header -> qase custom field id
    header = rows[header_idx]
    custom_idx = {}
    for src_header, cf_id in custom_cols.items():
        target = qc.norm_header(src_header)
        for i, h in enumerate(header):
            if qc.norm_header(h) == target:
                custom_idx[str(cf_id)] = i

    def cell(row: List[Any], field: str) -> str:
        i = mapping.get(field)
        return qc.clean(row[i]) if i is not None and i < len(row) else ""

    cases: List[Dict[str, Any]] = []
    current: Optional[Dict[str, Any]] = None
    last_top: List[str] = []
    last_sub: List[str] = []
    step_warn_prefix = ""

    for offset, row in enumerate(rows[header_idx + 1:], start=header_idx + 2):
        if not any(qc.clean(c) for c in row):
            continue
        ref = f"{sheet_name}!row {offset}"
        title = cell(row, "title")
        steps_txt, exp_txt, data_txt = cell(row, "steps"), cell(row, "expected"), cell(row, "data")

        suite_cell, sub_cell = cell(row, "suite"), cell(row, "sub_suite")
        if suite_cell:
            last_top, last_sub = qc.split_suite_path(suite_cell, sep), []
        if sub_cell:
            last_sub = qc.split_suite_path(sub_cell, sep)

        if title:
            c = qc.new_case()
            c["source_id"] = cell(row, "id")
            c["source_ref"] = ref
            c["title"] = title
            c["description"] = cell(row, "description")
            c["preconditions"] = cell(row, "preconditions")
            c["postconditions"] = cell(row, "postconditions")
            c["tags"] = qc.split_tags(cell(row, "tags"))
            if ffill_suite:
                c["suite_path"] = last_top + last_sub
            else:
                c["suite_path"] = qc.split_suite_path(suite_cell, sep) + qc.split_suite_path(sub_cell, sep)
            for key, i in mapping.items():              # cf_<id> columns keep raw text (empty included)
                if key.startswith("cf_"):
                    c["custom_field"][key[3:]] = qc.clean(row[i]) if i < len(row) else ""
            for f in ("priority", "severity", "type", "behavior", "automation", "status", "layer"):
                raw = cell(row, f)
                val = qc.normalize_enum(f, raw, value_maps.get(f))
                if raw and val is None:
                    warnings.append(f"{ref}: unknown {f} '{raw}' ignored (add it to value_maps in mapping.json)")
                c[f] = val or defaults.get(f)
            for cf_id, i in custom_idx.items():
                v = qc.clean(row[i]) if i < len(row) else ""
                if v:
                    c["custom_field"][cf_id] = v
            if len(title) > MAX_TITLE:
                warnings.append(f"{ref}: title longer than {MAX_TITLE} chars was truncated; full text moved to description")
                c["description"] = (title + ("\n\n" + c["description"] if c["description"] else ""))
                c["title"] = title[:MAX_TITLE - 1] + "…"
            cases.append(c)
            current = c
        elif current is None:
            if steps_txt or exp_txt:
                warnings.append(f"{ref}: step content before any test case title; row ignored")
            continue
        elif not (steps_txt or exp_txt or data_txt):
            # a row with only e.g. a module label or a note: nothing to attach
            warnings.append(f"{ref}: row has no title and no step content; ignored")
            continue

        # steps for this row (works for both 'one row per case' and 'one row per step')
        actions = qc.parse_numbered_list(steps_txt)
        expected = qc.parse_numbered_list(exp_txt)
        data = qc.parse_numbered_list(data_txt)
        if title and not actions and (expected or data):
            warnings.append(f"{ref}: has expected/data but no steps; expected result kept as a single step")
            actions = ["(see expected result)"]
        steps, w = qc.pair_steps(actions, expected, data)
        warnings += [f"{ref}: {x}" for x in w]
        current["steps"].extend(steps)

    # post checks
    seen: Dict[Tuple[str, ...], set] = {}
    for c in cases:
        key = tuple(c["suite_path"])
        titles = seen.setdefault(key, set())
        if c["title"].lower() in titles:
            warnings.append(f"{c['source_ref']}: duplicate title '{c['title']}' in the same suite")
        titles.add(c["title"].lower())
        if not c["steps"]:
            warnings.append(f"{c['source_ref']}: '{c['title']}' has no steps")
    return cases, warnings, errors


# --------------------------------------------------------------------------
# Qase CSV writer
# --------------------------------------------------------------------------
CSV_COLUMNS = ["{id}", "title", "description", "preconditions", "postconditions", "tags",
               "priority", "severity", "type", "behavior", "automation", "status", "is_flaky",
               "layer", "steps_type", "steps_actions", "steps_result", "steps_data",
               "milestone_id", "milestone", "suite_id", "suite_parent_id", "suite",
               "suite_without_cases", "parameters", "is_muted"]


def numbered(items: List[str]) -> str:
    return "\n".join(f"{i}. {t}" for i, t in enumerate(items, start=1))


def write_qase_csv(path: Path, cases: List[Dict[str, Any]], version: str,
                   template_header: Optional[List[str]] = None) -> None:
    id_col = "v2.id" if version == "v2" else "id"
    header = template_header or [id_col if c == "{id}" else c for c in CSV_COLUMNS]

    # suite table: path tuple -> (id, parent_id, title)
    suites: Dict[Tuple[str, ...], Tuple[int, str, str]] = {}
    for c in cases:
        p = tuple(c["suite_path"])
        for depth in range(1, len(p) + 1):
            sub = p[:depth]
            if sub not in suites:
                parent = suites[sub[:-1]][0] if depth > 1 else ""
                suites[sub] = (len(suites) + 1, str(parent), sub[-1])

    rows: List[Dict[str, str]] = []
    for sub, (sid, parent, title) in suites.items():
        rows.append({"suite_id": str(sid), "suite_parent_id": parent, "suite": title,
                     "suite_without_cases": "1"})
    for n, c in enumerate(cases, start=1):
        p = tuple(c["suite_path"])
        sid, parent, stitle = suites[p] if p else ("", "", "")
        acts = numbered([s["action"] for s in c["steps"]])
        has_exp = any(s["expected_result"] for s in c["steps"])
        has_dat = any(s["data"] for s in c["steps"])
        # keep positions aligned: step numbers without content stay in sequence
        exp = numbered([s["expected_result"] for s in c["steps"]]) if has_exp else ""
        dat = numbered([s["data"] for s in c["steps"]]) if has_dat else ""
        auto = {"is-not-automated": "is-not-automated", "to-be-automated": "to-be-automated",
                "automated": "automated"}.get(c.get("automation") or "", "")
        row = {
            "id": str(n), "v2.id": str(n), "title": c["title"], "description": c["description"],
            "preconditions": c["preconditions"], "postconditions": c["postconditions"],
            "tags": ",".join(c["tags"]), "priority": c.get("priority") or "",
            "severity": c.get("severity") or "", "type": c.get("type") or "",
            "behavior": c.get("behavior") or "", "automation": auto, "status": c.get("status") or "",
            "layer": c.get("layer") or "", "steps_type": "classic" if acts else "",
            "steps_actions": acts, "steps_result": exp, "steps_results": exp, "steps_data": dat,
            "suite_id": str(sid), "suite_parent_id": parent, "suite": stitle,
        }
        rows.append(row)

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_MINIMAL)
        w.writerow(header)
        for r in rows:
            w.writerow([r.get(h, "") for h in header])


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path, help=".xlsx / .csv / .tsv test case sheet")
    ap.add_argument("--out-dir", type=Path, default=Path("out"))
    ap.add_argument("--sheet", help="worksheet name (xlsx only; default: first sheet)")
    ap.add_argument("--mapping", type=Path, help="mapping.json with column overrides, defaults, value_maps")
    ap.add_argument("--csv-version", choices=["v1", "v2"], default="v1",
                    help="header flavour of the Qase CSV (default v1 = documented numbered-line steps)")
    ap.add_argument("--header-from", type=Path,
                    help="a CSV exported from Qase; its header row is reused verbatim (safest for the CSV path)")
    ap.add_argument("--no-csv", action="store_true", help="skip writing qase-import.csv")
    ap.add_argument("--strict", action="store_true", help="exit with code 2 when there are warnings")
    args = ap.parse_args(argv)

    cfg: Dict[str, Any] = qc.read_json(args.mapping) if args.mapping else {}
    rows, sheet_name = read_table(args.source, args.sheet or cfg.get("sheet"))
    if not rows:
        raise SystemExit("The source file is empty.")
    overrides = cfg.get("columns", {})
    header_idx = cfg.get("header_row")
    header_idx = (int(header_idx) - 1) if header_idx else find_header_row(rows, overrides.get("title"))
    mapping, unmapped = map_columns(rows[header_idx], overrides)
    if "title" not in mapping:
        raise SystemExit("Could not find a title column. Add {\"columns\": {\"title\": \"<header>\"}} "
                         f"to mapping.json. Headers seen: {[str(h) for h in rows[header_idx] if h]}")

    cases, warnings, errors = build_cases(rows, header_idx, mapping, cfg, sheet_name)

    out = args.out_dir
    qc.write_json(out / "qase-cases.json", {
        "generated_from": args.source.name, "sheet": sheet_name, "cases": cases})
    if not args.no_csv:
        template = None
        if args.header_from:
            template = next(csv.reader(io.StringIO(args.header_from.read_text(encoding="utf-8-sig"))))
        write_qase_csv(out / "qase-import.csv", cases, args.csv_version, template)
    report = {
        "source": args.source.name, "sheet": sheet_name, "header_row": header_idx + 1,
        "mapped_columns": {f: str(rows[header_idx][i]) for f, i in mapping.items()},
        "unmapped_columns": unmapped, "cases": len(cases),
        "suites": len({tuple(c["suite_path"][:d]) for c in cases for d in range(1, len(c["suite_path"]) + 1)}),
        "steps": sum(len(c["steps"]) for c in cases), "warnings": warnings, "errors": errors,
    }
    qc.write_json(out / "conversion-report.json", report)

    print(f"Converted {report['cases']} cases, {report['steps']} steps, {report['suites']} suites "
          f"from '{sheet_name}' (header row {report['header_row']}).")
    print("Mapped columns:", ", ".join(f"{k}<-{v}" for k, v in report["mapped_columns"].items()))
    if unmapped:
        print("Unmapped columns (ignored):", ", ".join(unmapped))
    for w in warnings[:30]:
        print("WARNING:", w)
    if len(warnings) > 30:
        print(f"... and {len(warnings) - 30} more warnings in conversion-report.json")
    print(f"Wrote: {out / 'qase-cases.json'}" + ("" if args.no_csv else f", {out / 'qase-import.csv'}"))
    if errors:
        return 1
    return 2 if (args.strict and warnings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
