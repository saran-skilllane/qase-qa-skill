#!/usr/bin/env python3
"""Create a Qase test run from a test-result sheet and post one result per test case.

Input : a CSV result sheet (see references/template.md). The 'TC ID' column must hold the Qase case id
        as shown in the Qase UI (MAP-123). Rows whose TC ID is not in that form for this project (for example the rows
        that could not be mapped to a Qase case) are SKIPPED and are never part of the run.
Mode  : DRY-RUN by default (offline, no token). --check adds read-only API calls. --apply writes.

What is written to Qase with --apply
  1. one test run (POST /run/<CODE>) that contains exactly the matched cases
  2. one result per case (POST /result/<CODE>/<run>/bulk): status + a comment 'Test Result' linking to the result URL
Nothing else is created or changed. Attachments (uploading result files) are NOT done by this script.

Environment (or a .env file in the current directory):
  QASE_API_TOKEN     API token (never pass it on the command line, never commit it)
  QASE_PROJECT_CODE  optional default for --project
  QASE_API_BASE      optional, default https://api.qase.io/v1

Examples
  python create_test_run.py results.csv --project MAP --title "Regression Oct 2026"                  # dry-run
  python create_test_run.py results.csv --project MAP --title "Regression Oct 2026" --check
  python create_test_run.py results.csv --project MAP --title "Trial" --limit 5 --apply              # small trial
  python create_test_run.py results.csv --project MAP --title "Regression Oct 2026" --apply
  python create_test_run.py results.csv --project MAP --run-id 12 --apply                            # resume a run
"""
from __future__ import annotations

import argparse
import collections
import csv
import difflib
import io
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qase_api import QaseClient, QaseError, project_code  # noqa: E402

REQUIRED = ["TC ID", "Test Status"]
USED_OPTIONAL = ["Qase suite", "Test title", "Test Result Link"]
IGNORED = ["Linked Bug", "Old Test Result", "Note", "Reclassified", "ผล automate", "Result link type"]   # never read
STATUS = {"PASSED": "passed", "FAILED": "failed", "SKIPPED": "skipped", "BLOCKED": "blocked", "INVALID": "invalid"}
QASE_ID = re.compile(r"^\s*([A-Za-z0-9]{2,10})-(\d+)\s*$")
URL = re.compile(r"https?://[^\s<>\"']+")
ABORT_AFTER_FAILURES = 10
BATCH = 100


def norm(s: Any) -> str:
    return " ".join(str(s or "").split()).casefold()


def load_dotenv(path: Optional[Path] = None) -> None:
    p = Path(path) if path else Path.cwd() / ".env"
    if not p.is_file():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


# --------------------------------------------------------------------------
# Reading the sheet
# --------------------------------------------------------------------------

COMMENT_LABEL = "Test Result"


def _md_target(url: str) -> str:
    return url.replace("(", "%28").replace(")", "%29").replace(" ", "%20")


def build_comment(row: Dict[str, str], style: str = "link") -> str:
    """Comment posted with the result.
    style 'link'  : Markdown link whose text is 'Test Result':  [Test Result](https://...)
                    (several URLs: 'Test Result 1', 'Test Result 2' ... separated by a blank line)
    style 'plain' : the word 'Test Result' on the first line and each URL on its own line."""
    cell = row.get("Test Result Link") or ""
    urls = list(dict.fromkeys(URL.findall(cell)))
    if not urls:
        raw = " ".join(cell.split())
        return f"{COMMENT_LABEL}\n{raw}" if raw else f"{COMMENT_LABEL}: no link in the sheet."
    if style == "plain":
        return COMMENT_LABEL + "\n" + "\n".join(urls)
    if len(urls) == 1:
        return f"[{COMMENT_LABEL}]({_md_target(urls[0])})"
    return "\n\n".join(f"[{COMMENT_LABEL} {i}]({_md_target(u)})" for i, u in enumerate(urls, start=1))


def read_sheet(path: Path, code: str, style: str = "link") -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[str]]:
    """Return (rows to send, skipped rows, errors). Errors make the run stop before anything is written."""
    raw = path.read_bytes().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(raw, newline=""))
    head = reader.fieldnames or []
    missing = [c for c in REQUIRED if c not in head]
    if missing:
        raise SystemExit(f"Columns missing in the sheet: {missing}. Columns found: {head}")
    todo: List[Dict[str, Any]] = []
    skipped: List[Dict[str, Any]] = []
    errors: List[str] = []
    seen: Dict[int, int] = {}
    for n, r in enumerate(reader, start=2):
        title = (r.get("Test title") or "").strip()
        m = QASE_ID.match(r.get("TC ID") or "")
        if not m or m.group(1).upper() != code:     # e.g. 001, TC_013 or TC-009 (a source id, not a Qase id)
            skipped.append({"row": n, "tc_id": r.get("TC ID", ""), "title": title,
                            "reason": f"TC ID is not a {code}-<number> Qase id: not mapped, left out of the run"})
            continue
        status = STATUS.get((r.get("Test Status") or "").strip().upper())
        if status is None:
            errors.append(f"row {n}: Test Status '{r.get('Test Status')}' is not one of {', '.join(STATUS)}")
            continue
        cid = int(m.group(2))
        if cid in seen:
            errors.append(f"row {n}: Qase case {code}-{cid} appears twice (first on row {seen[cid]})")
            continue
        seen[cid] = n
        todo.append({"row": n, "case_id": cid, "title": title, "suite": (r.get("Qase suite") or "").strip(),
                     "status": status, "comment": build_comment(r, style)})
    return todo, skipped, errors


# --------------------------------------------------------------------------
# Checks against Qase (read-only)
# --------------------------------------------------------------------------

def same_title(qase_title: str, sheet_title: str) -> bool:
    q, s = norm(qase_title), norm(sheet_title)
    if not s or q == s:
        return True
    if q.endswith("…") and s.startswith(q[:-1].rstrip()):            # Qase shortened a title to 255 characters
        return True
    return difflib.SequenceMatcher(None, q, s).ratio() >= 0.6


def check_cases(client: QaseClient, code: str, todo: List[Dict[str, Any]]) -> Tuple[List[str], List[str]]:
    """(missing case ids, title mismatches): protects against a stale or wrong TC ID mapping."""
    by_id = {int(c["id"]): c for c in client.list_cases(code)}
    missing, mismatch = [], []
    for t in todo:
        c = by_id.get(t["case_id"])
        if c is None:
            missing.append(f"row {t['row']}: {code}-{t['case_id']} does not exist in Qase")
        elif not same_title(c.get("title", ""), t["title"]):
            mismatch.append(f"row {t['row']}: {code}-{t['case_id']} is '{(c.get('title') or '')[:60]}' in Qase "
                            f"but '{t['title'][:60]}' in the sheet")
    return missing, mismatch


# --------------------------------------------------------------------------
# Sending results
# --------------------------------------------------------------------------

def send_results(client: QaseClient, code: str, run_id: int, items: List[Dict[str, Any]],
                 done: List[int], failed: List[Dict[str, Any]]) -> None:
    if not items:
        return
    payload = [{"case_id": i["case_id"], "status": i["status"], "comment": i["comment"]} for i in items]
    try:
        client.create_results_bulk(code, run_id, payload)
    except QaseError as exc:
        if exc.status == 413 and len(items) > 1:
            mid = len(items) // 2
            send_results(client, code, run_id, items[:mid], done, failed)
            send_results(client, code, run_id, items[mid:], done, failed)
            return
        if 400 <= exc.status < 500 and exc.status not in (401, 403, 404) and len(items) > 1:
            for it in items:                                   # find the offending result
                send_results(client, code, run_id, [it], done, failed)
            return
        for it in items:
            failed.append({"row": it["row"], "case": f"{code}-{it['case_id']}", "error": str(exc)})
        if exc.status in (401, 403, 404):
            raise
        return
    done.extend(i["case_id"] for i in items)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet", type=Path, help="test result sheet (.csv)")
    ap.add_argument("--project", help="Qase project code or project URL (or QASE_PROJECT_CODE)")
    ap.add_argument("--title", help="title of the new test run (required unless --run-id is given)")
    ap.add_argument("--description", default="", help="description of the run")
    ap.add_argument("--run-id", type=int, help="post results into this existing run instead of creating one "
                                               "(cases that already have a result in it are skipped)")
    ap.add_argument("--limit", type=int, help="only the first N rows to send (use 3-5 for a trial)")
    ap.add_argument("--environment-id", type=int)
    ap.add_argument("--milestone-id", type=int)
    ap.add_argument("--tag", action="append", default=[], help="tag for the run (repeatable)")
    ap.add_argument("--check", action="store_true", help="dry-run plus read-only API calls")
    ap.add_argument("--apply", action="store_true", help="create the run and post the results")
    ap.add_argument("--comment-style", choices=["link", "plain"], default="link",
                    help="link: [Test Result](url) Markdown link (default); plain: 'Test Result' then the URL on the next line")
    ap.add_argument("--allow-title-mismatch", action="store_true",
                    help="continue although a sheet title differs from the Qase case title")
    ap.add_argument("--report", type=Path, default=Path("out/run-report.json"))
    ap.add_argument("--env-file", type=Path)
    ap.add_argument("--base-url")
    args = ap.parse_args(argv)

    load_dotenv(args.env_file)
    try:
        code = project_code(args.project or os.environ.get("QASE_PROJECT_CODE", ""))
    except QaseError as exc:
        raise SystemExit(f"Project code missing or invalid: {exc}")
    if not args.run_id and not args.title:
        raise SystemExit("--title is required to create a run (or pass --run-id to use an existing one)")
    if not args.sheet.is_file():
        raise SystemExit(f"Result sheet not found: {args.sheet}")

    todo, skipped, errors = read_sheet(args.sheet, code, args.comment_style)
    if errors:
        shown = "\n".join("  " + e for e in errors[:30])
        raise SystemExit(f"{len(errors)} problem(s) in the sheet; nothing was sent:\n{shown}"
                         + (f"\n  ... and {len(errors) - 30} more" if len(errors) > 30 else ""))
    if not todo:
        raise SystemExit(f"No rows with a {code}-<number> Qase id in the TC ID column. Map the sheet first "
                         "(map_sheet_ids_to_qase.py in the qase-testcase skill).")
    if len(skipped) > max(10, (len(skipped) + len(todo)) // 10):
        print(f"WARNING: {len(skipped)} of {len(skipped) + len(todo)} rows have no {code}-<number> id and are left out. "
              f"Check that the sheet was mapped to the right project.")
    total_rows = len(todo)
    if args.limit:
        todo = todo[: args.limit]

    mode = "APPLY" if args.apply else ("CHECK" if args.check else "DRY-RUN")
    by_status = collections.Counter(t["status"] for t in todo)
    by_suite = collections.Counter(t["suite"] or "(no suite)" for t in todo)
    print(f"[{mode}] sheet rows to send: {len(todo)}" + (f" (first {args.limit} of {total_rows})" if args.limit else "")
          + f"; left out (no Qase id): {len(skipped)}")
    print("  status: " + ", ".join(f"{k} {v}" for k, v in sorted(by_status.items())))
    for suite, n in by_suite.items():
        print(f"  {suite[:70]:<70} {n}")
    for s in skipped:
        print(f"  LEFT OUT row {s['row']}: {s['tc_id']} | {s['title'][:60]} | {s['reason']}")
    if sum(1 for t in todo if "no link in the sheet" in t["comment"]):
        print(f"  note: {sum(1 for t in todo if 'no link in the sheet' in t['comment'])} row(s) have no result link; "
              f"their comment says so")

    client: Optional[QaseClient] = None
    run_id = args.run_id
    already: set = set()
    if args.check or args.apply:
        client = QaseClient(base_url=args.base_url)
        try:
            print(f"Project OK: {client.get_project(code).get('title')} ({code})")
        except QaseError as exc:
            raise SystemExit(f"Cannot open project '{code}': {exc}")
        missing, mismatch = check_cases(client, code, todo)
        if missing:
            raise SystemExit("Cases not found in Qase; nothing was sent:\n  " + "\n  ".join(missing[:30]))
        if mismatch:
            print(f"WARNING: {len(mismatch)} sheet title(s) differ from the Qase case:")
            for m in mismatch[:15]:
                print("  " + m)
            if args.apply and not args.allow_title_mismatch:
                raise SystemExit("Stopped: the TC ID mapping may be wrong. Fix the sheet, or pass "
                                 "--allow-title-mismatch if the titles were edited on purpose.")
        print(f"Check OK: all {len(todo)} case ids exist in {code}.")
        if run_id:
            run = client.get_run(code, run_id)
            print(f"Existing run: #{run_id} '{run.get('title')}'")
            already = {int(r.get("case_id")) for r in client.list_results(code, run_id) if r.get("case_id") is not None}
            if already:
                print(f"  {len(already & {t['case_id'] for t in todo})} case(s) already have a result in this run "
                      f"and will be skipped")
        else:
            clash = [r for r in client.list_runs(code) if norm(r.get("title")) == norm(args.title)]
            if clash:
                raise SystemExit(f"A run titled '{args.title}' already exists (#{clash[0].get('id')}). Posting again "
                                 f"would duplicate results. Use another title, or --run-id {clash[0].get('id')} "
                                 f"to continue that run.")
    pending = [t for t in todo if t["case_id"] not in already]

    if not args.apply:
        sample = pending[0] if pending else todo[0]
        print("Sample result:\n" + json.dumps({"case_id": sample["case_id"], "status": sample["status"],
                                              "comment": sample["comment"]}, ensure_ascii=False, indent=2))
        if not run_id:
            body = {"title": args.title, "cases": [t["case_id"] for t in todo]}
            print(f"Run to create: '{args.title}' with {len(body['cases'])} case(s)")
            print("Nothing was written to Qase. Re-run with --apply to create the run and post the results.")
            return 0
        if args.check:
            for t in todo:
                state = "already has a result, skipped" if t["case_id"] in already else "to post"
                print(f"  {code}-{t['case_id']:<6} {t['status']:<8} {state:<30} {t['title'][:60]}")
        print(f"Nothing was written to Qase. Re-run with --apply to post the {len(pending)} result(s) into run #{run_id}.")
        return 0

    # ---- apply ----------------------------------------------------------
    assert client is not None
    created_run = False
    if not run_id:
        body: Dict[str, Any] = {"title": args.title, "cases": [t["case_id"] for t in todo]}
        if args.description:
            body["description"] = args.description
        if args.environment_id:
            body["environment_id"] = args.environment_id
        if args.milestone_id:
            body["milestone_id"] = args.milestone_id
        if args.tag:
            body["tags"] = args.tag
        run_id = client.create_run(code, body)
        created_run = True
        print(f"Run created: #{run_id} '{args.title}' with {len(body['cases'])} case(s)")

    done: List[int] = []
    failed: List[Dict[str, Any]] = []
    for i in range(0, len(pending), BATCH):
        send_results(client, code, run_id, pending[i:i + BATCH], done, failed)
        print(f"  sent {min(i + BATCH, len(pending))}/{len(pending)}  ok {len(done)}  failed {len(failed)}")
        if not done and len(failed) >= ABORT_AFTER_FAILURES:
            for err in list(dict.fromkeys(f["error"] for f in failed))[:3]:
                print(f"    reason: {err[:400]}")
            print(f"\nSTOPPED EARLY: the first {len(failed)} results all failed, so the problem is systematic. "
                  f"The run #{run_id} exists (empty). Fix the reason above, then continue with --run-id {run_id}.")
            _report(args.report, code, run_id, created_run, done, failed, skipped, True)
            return 1

    url = f"https://app.qase.io/run/{code}/dashboard/{run_id}"
    print(f"Done. Run #{run_id}: results posted {len(done)}, failed {len(failed)}, "
          f"already had a result {len(todo) - len(pending)}, left out {len(skipped)}.\n  {url}")
    for f in failed[:10]:
        print("FAILED:", f["case"], "-", f["error"])
    _report(args.report, code, run_id, created_run, done, failed, skipped, False)
    return 1 if failed else 0


def _report(path: Path, code: str, run_id: int, created: bool, done: List[int], failed: List[Dict[str, Any]],
            skipped: List[Dict[str, Any]], stopped: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"project": code, "run_id": run_id, "run_created_now": created,
                                "posted": len(done), "failed": failed, "left_out": skipped,
                                "stopped_early": stopped}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except QaseError as exc:
        raise SystemExit(f"Qase API error: {exc}")
