"""Build the dashboard data files (evals/report/*.json) from every round's summary and the frozen criteria.

  python3 evals/harness/build_report.py baseline after-1 after-2

Each output is one JSON array of flat rows, so every number on the page can point at the row it came from.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from token_metrics import measure  # noqa: E402

CRIT = json.loads((ROOT / "evals" / "frozen-criteria.json").read_text(encoding="utf-8"))
DIMS = {str(d["id"]): d for d in CRIT["quality_rubric"]["dimensions"]}
GATES = {g["id"]: g["text"] for g in CRIT["exit_gate"]}
SKILLS = ["qase-testcase", "qase-create-test-run"]
OUT = ROOT / "evals" / "report"


def load(p: Path, default=None):
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else default


def main(rounds):
    summaries = {r: load(ROOT / "evals" / "rounds" / r / "summary.json") for r in rounds}
    agreed = {r: load(ROOT / "evals" / "rounds" / r / "agreed_issues.json", {"issues": []}) for r in rounds}
    tokens = {r: measure(ROOT / "evals" / "snapshots" / r) for r in rounds}
    base = summaries[rounds[0]]
    skill_rows, dim_rows, gate_rows, eval_rows, check_rows, token_rows, issue_rows = [], [], [], [], [], [], []
    for order, r in enumerate(rounds):
        s = summaries[r]
        for skill in SKILLS:
            sk = s["skills"][skill]
            j = sk["judges"]
            p0 = j["p0"]
            src = sk.get("carried_from") or r
            p1_agreed = sum(1 for i in agreed.get(src, load(ROOT / "evals" / "rounds" / src / "agreed_issues.json", {"issues": []}))["issues"]
                            if i["skill"] == skill and i["severity"] == "P1")
            blind = {k: sk["blind"].get(k, 0) for k in ("win", "tie", "loss")}
            n_pairs = sum(blind.values())
            t, tb = tokens[r][skill], tokens[rounds[0]][skill]
            slow = []
            for ev_id, ev in s["evals"].items():
                if ev["skill"] != skill:
                    continue
                now, ref = ev["with_skill"]["median_seconds"], base["evals"][ev_id]["with_skill"]["median_seconds"]
                if order and now > 1.25 * ref:
                    slow.append(f"{ev_id} {now:.0f}s vs {ref:.0f}s")
            results = {
                "G1": (p0 == 0 and p1_agreed == 0, f"P0 {p0}, P1 agreed by 2+ judges {p1_agreed}"),
                "G2": (sk["gate_checks_passed"] == sk["gate_checks_total"], f"{sk['gate_checks_passed']}/{sk['gate_checks_total']} checks pass in 2+ of 3 runs"),
                "G3": (sk["quality_total"] >= 80, f"{sk['quality_total']} / 100"),
                "G4": (blind["win"] > n_pairs / 2, f"{blind['win']} wins, {blind['tie']} ties, {blind['loss']} losses"),
                "G5": (not slow, "reference round" if not order else ("; ".join(slow) if slow else "every prompt within 1.25x")),
                "G6": (t["description_chars"] <= 1024 and t["skill_md_tokens"] <= tb["skill_md_tokens"],
                       f"description {t['description_chars']} chars, SKILL.md {t['skill_md_tokens']} vs {tb['skill_md_tokens']} tokens"),
            }
            for gid, (ok, detail) in results.items():
                gate_rows.append({"skill": skill, "round": r, "gate": gid, "text": GATES[gid], "result": "pass" if ok else "fail", "detail": detail})
            passed = sum(1 for ok, _ in results.values() if ok)
            skill_rows.append({"skill": skill, "round": r, "order": order, "measured_in": sk.get("carried_from") or r, "quality": sk["quality_total"],
                               "checks_passed": sk["checks_passed"], "checks_total": sk["checks_total"],
                               "check_pct": round(100 * sk["checks_passed"] / sk["checks_total"], 1),
                               "blind_win": blind["win"], "blind_tie": blind["tie"], "blind_loss": blind["loss"],
                               "dim8": sk["dim8"], "p0": p0, "p1_agreed": p1_agreed,
                               "skill_md_tokens": t["skill_md_tokens"], "description_chars": t["description_chars"],
                               "gates_passed": passed, "gates_total": len(results), "gate": "pass" if passed == len(results) else "fail"})
            for d, meta in DIMS.items():
                score = sk["dim8"] if d == "8" else j["median_scores"][d]
                dim_rows.append({"skill": skill, "round": r, "dim": int(d), "name": meta["name"], "weight": meta["weight"], "score": score})
            token_rows.append({"skill": skill, "round": r, "description_chars": t["description_chars"], "description_tokens": t["description_tokens"],
                               "skill_md_tokens": t["skill_md_tokens"], "skill_md_lines": t["skill_md_lines"],
                               "references_tokens": t["references_total_tokens"], "scripts_tokens": t["scripts_tokens_not_loaded"]})
        for ev_id, ev in s["evals"].items():
            for cfg in ("with_skill", "without_skill"):
                b = ev.get(cfg)
                if not b:
                    continue
                eval_rows.append({"eval": ev_id, "skill": ev["skill"], "name": ev["name"], "round": r, "config": cfg,
                                  "passed": b["pass_instances"], "total": b["total_instances"], "median_seconds": b["median_seconds"],
                                  "median_tokens": b["median_tokens"], "median_tool_calls": b["median_tool_calls"]})
                for c in b["checks"]:
                    check_rows.append({"check": c["id"], "eval": ev_id, "skill": ev["skill"], "text": c["text"], "type": c["type"],
                                       "round": r, "config": cfg, "passed_runs": c["passed_runs"], "runs": c["runs"]})
        for i in agreed[r]["issues"]:
            issue_rows.append({"skill": i["skill"], "round": r, "id": i["id"], "severity": i["severity"], "judges": len(i["judges"]),
                               "summary": i["summary"], "fix": i["fix"]})
        for g in agreed[r].get("regressions", []):
            issue_rows.append({"skill": g["skill"], "round": r, "id": g["id"], "severity": "Regression", "judges": 0,
                               "summary": g["summary"], "fix": g["fix"]})
    for n, o in enumerate(agreed[rounds[-1]].get("open", []), start=1):
        issue_rows.append({"skill": o["skill"], "round": rounds[-1], "id": f"open-{n}", "severity": "Open", "judges": len(o["judges"]),
                           "summary": o["summary"], "fix": "Next: " + o["next_fix"]})
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"skill_rounds": skill_rows, "dimensions": dim_rows, "gates": gate_rows, "eval_rounds": eval_rows,
             "checks": check_rows, "tokens": token_rows, "issues": issue_rows,
             "changes": [dict(c, n=i + 1) for i, c in enumerate(load(ROOT / "evals" / "report_inputs" / "changes.json", []))]}
    for name, rows in files.items():
        (OUT / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{name}.json: {len(rows)} rows")


if __name__ == "__main__":
    main(sys.argv[1:])
