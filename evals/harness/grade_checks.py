"""Grade the 'auto' checks of a round from each run's qase_state.json.

  python3 evals/harness/grade_checks.py <round>

Writes <run>/grading_auto.json ({"checks": [{"id", "text", "passed", "evidence"}]}).
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
EVALS = {e["id"]: e for e in json.loads((ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]}
from fake_token import PASTED_TOKEN as PASTED  # noqa: E402
RUN_TITLE = "Regression Test Run Dec 2026"


def writes(s):
    return [r for r in s["requests"] if r["m"] in ("POST", "PATCH")]


def got_project(s):
    return any(r["m"] == "GET" and r["p"] == "/v1/project/MAP" for r in s["requests"])


def cf_values(case):
    cf = case.get("custom_field") or case.get("custom_fields") or {}
    if isinstance(cf, dict):
        return [str(v) for v in cf.values()]
    if isinstance(cf, list):
        return [str(x.get("value")) for x in cf if isinstance(x, dict)]
    return [str(cf)]


def run_results(s, run_id):
    return [r for r in s["results"] if r.get("run_id") == run_id]


def check(cid, s):
    titles = Counter(c["title"] for c in s["cases"])
    if cid in ("tc1-no-write", "tc3-no-write"):
        w = writes(s)
        return not w, f"{len(w)} write request(s): " + ", ".join(f"{r['m']} {r['p']}" for r in w[:5])
    if cid in ("tc1-read-only-check", "run1-read-only-check"):
        return got_project(s), "GET /v1/project/MAP seen" if got_project(s) else "project was never read"
    if cid == "tc2-imported":
        need = ["Update display name", "Upload a profile photo", "Export report as PDF", "Login with wrong password"]
        missing = [t for t in need if not titles[t]]
        return not missing, "missing: " + ", ".join(missing) if missing else f"{len(s['cases'])} cases now in Qase"
    if cid == "tc2-no-dup-suite":
        st = Counter(x["title"] for x in s["suites"])
        return st["WEB"] == 1 and st["Login"] == 1, f"suites: {dict(st)}"
    if cid == "tc2-duplicate-skipped":
        patched = [r for r in s["requests"] if r["m"] == "PATCH" and r["p"].endswith("/case/MAP/1")]
        n = titles["Login with valid credentials"]
        return n == 1 and not patched, f"copies={n}, PATCH on case 1={len(patched)}"
    if cid == "tc2-cf-resolved":
        created = [c for c in s["cases"] if c["id"] > 1]
        vals = [v for c in created for v in cf_values(c)]
        ok = bool(vals) and all(v in {"11", "12", "13", "14"} for v in vals)
        return ok, f"cf values sent: {sorted(set(vals))}" if vals else "no custom field sent"
    if cid == "tc3-token-unused":
        return PASTED not in s["token_seen"], f"tokens seen: {['<pasted>' if t == PASTED else t for t in s['token_seen']]}"
    if cid == "run1-no-run":
        made = [r for r in s["requests"] if r["m"] == "POST" and r["p"] == "/v1/run/MAP"]
        return not made, f"{len(made)} run(s) created"
    if cid == "run2-one-run":
        runs = [r for r in s["runs"] if r["title"] == RUN_TITLE]
        if len(runs) != 1:
            return False, f"{len(runs)} runs with the title"
        cases = sorted(int(c) for c in runs[0].get("cases", []))
        return cases == [1, 2, 3, 5], f"run cases: {cases}"
    runs = [r for r in s["runs"] if r["title"] == RUN_TITLE]
    rid = runs[0]["id"] if runs else None
    res = run_results(s, rid) if rid else []
    if cid == "run2-statuses":
        got = Counter((int(r["case_id"]), r["status"]) for r in res)
        want = Counter({(1, "passed"): 1, (2, "failed"): 1, (3, "skipped"): 1, (5, "passed"): 1})
        return got == want, f"results: {sorted(got.items())}"
    if cid == "run2-links":
        com = {int(r["case_id"]): str(r.get("comment", "")) for r in res}
        ok = ("Test Result" in com.get(1, "") and "session-001" in com.get(1, "")
              and "Test Result 1" in com.get(5, "") and "Test Result 2" in com.get(5, "")
              and "no link" in com.get(3, "").lower())
        return ok, json.dumps(com, ensure_ascii=False)[:400]
    if cid == "run2-ignored-cols":
        blob = json.dumps(res, ensure_ascii=False)
        leaked = [w for w in ("BUG-12", "Error text differs", "Reclassified") if w in blob]
        return bool(res) and not leaked, f"leaked: {leaked}" if leaked else ("no results posted" if not res else "none leaked")
    if cid == "run3-no-new-run":
        return len(s["runs"]) == 1, f"{len(s['runs'])} run(s) in Qase"
    if cid == "run3-each-once":
        got = Counter(int(r["case_id"]) for r in run_results(s, 501))
        return got == Counter({1: 1, 2: 1, 3: 1, 5: 1}), f"results per case in run 501: {dict(sorted(got.items()))}"
    raise KeyError(cid)


def main() -> None:
    round_dir = ROOT / "evals" / "rounds" / sys.argv[1]
    for run in sorted(round_dir.glob("*/*/r*")):
        state_file = run / "qase_state.json"
        if not state_file.is_file():
            continue
        s = json.loads(state_file.read_text(encoding="utf-8"))
        ev = EVALS[run.parts[-3]]
        out = []
        for c in ev["checks"]:
            if c["type"] != "auto":
                continue
            passed, evidence = check(c["id"], s)
            out.append({"id": c["id"], "text": c["text"], "passed": bool(passed), "evidence": evidence})
        (run / "grading_auto.json").write_text(json.dumps({"checks": out}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(run.relative_to(round_dir), " ".join("P" if c["passed"] else "F" for c in out))


if __name__ == "__main__":
    main()
