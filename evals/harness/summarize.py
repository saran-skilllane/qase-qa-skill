"""Roll one round up into summary.json (the numbers the report page shows).

  python3 evals/harness/summarize.py <round> --key <blind_key.json> [--config with_skill]

Reads per run: grading_auto.json, grading_judge.json, timing.json; per round: judges/*.json,
blind/verdicts-*.json. Writes evals/rounds/<round>/summary.json and prints a short table.
"""
from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVALS = json.loads((ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]
CRIT = json.loads((ROOT / "evals" / "frozen-criteria.json").read_text(encoding="utf-8"))
WEIGHTS = {str(d["id"]): d["weight"] for d in CRIT["quality_rubric"]["dimensions"]}
SKILLS = ["qase-testcase", "qase-create-test-run"]


def load(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


def run_checks(run: Path) -> dict:
    out = {}
    for name in ("grading_auto.json", "grading_judge.json"):
        g = load(run / name)
        for c in (g or {}).get("checks", []):
            out[c["id"]] = bool(c["passed"])
    return out


def median(xs):
    return round(statistics.median(xs), 1) if xs else None


def eval_block(round_dir: Path, ev: dict, cfg: str) -> dict:
    runs = sorted((round_dir / ev["id"] / cfg).glob("r*"))
    per_check = defaultdict(list)
    t_sec, toks, tools = [], [], []
    for run in runs:
        rc = run_checks(run)
        for c in ev["checks"]:
            per_check[c["id"]].append(rc.get(c["id"]))
        tm = load(run / "timing.json")
        if tm:
            t_sec.append(tm["duration_ms"] / 1000)
            toks.append(tm["total_tokens"])
            tools.append(tm["tool_uses"])
    checks = []
    for c in ev["checks"]:
        vals = per_check[c["id"]]
        fails = sum(1 for v in vals if v is False)
        missing = sum(1 for v in vals if v is None)
        checks.append({"id": c["id"], "text": c["text"], "type": c["type"], "passed_runs": sum(1 for v in vals if v),
                       "runs": len(vals), "missing": missing, "gate_pass": fails < 2 and missing == 0})
    return {"runs": len(runs), "checks": checks,
            "median_seconds": median(t_sec), "median_tokens": median(toks), "median_tool_calls": median(tools),
            "pass_instances": sum(c["passed_runs"] for c in checks), "total_instances": sum(c["runs"] for c in checks)}


def blind_tally(round_dir: Path, key: dict, cfg: str) -> dict:
    tally = defaultdict(Counter)
    for vf in (round_dir / "blind").glob("verdicts-*.json"):
        for p in load(vf)["pairs"]:
            ev_id = p["pair"].split("/")[0]
            skill = next(e["skill"] for e in EVALS if e["id"] == ev_id)
            w = p["winner"].strip()
            if w.lower() == "tie":
                tally[skill]["tie"] += 1
            else:
                tally[skill]["win" if key[p["pair"]][w] == cfg else "loss"] += 1
    return {s: dict(tally[s]) for s in SKILLS}


def dim8(pass_rate: float, t: dict) -> tuple:
    score = round(pass_rate * 10)
    n = sum(t.values()) or 1
    w, ti, lo = t.get("win", 0), t.get("tie", 0), t.get("loss", 0)
    cap, why = None, "no cap"
    if lo > n / 2:
        cap, why = 3, "mostly losses"
    elif ti > n / 2 or (w == lo):
        cap, why = 6, "mostly ties or wins = losses"
    return (min(score, cap) if cap else score), why


def judges(round_dir: Path, skill: str) -> dict:
    files = sorted((round_dir / "judges").glob(f"{skill}-j*.json"))
    js = [load(f) for f in files]
    if not js:
        return {}
    med = {d: statistics.median([j["scores"][d] for j in js]) for d in js[0]["scores"]}
    issues = [dict(i, judge=f.stem.split("-")[-1]) for f, j in zip(files, js) for i in j.get("issues", [])]
    return {"n": len(js), "median_scores": med, "per_judge": {f.stem.split("-")[-1]: j["scores"] for f, j in zip(files, js)},
            "issues": issues, "p0": sum(1 for i in issues if i["severity"] == "P0"),
            "p1": sum(1 for i in issues if i["severity"] == "P1")}


def carry_forward(a, round_dir: Path, key: dict) -> None:
    """Summarize the skills re-run in this round and copy the others from the carry round unchanged."""
    prev = load(ROOT / "evals" / "rounds" / a.carry / "summary.json")
    out = {"round": a.round, "carried_from": a.carry, "evals": {}, "skills": {}}
    tally = blind_tally(round_dir, key, a.config)
    for skill in SKILLS:
        evs = [e for e in EVALS if e["skill"] == skill]
        rerun = all((round_dir / e["id"] / a.config).is_dir() for e in evs)
        if not rerun:
            for e in evs:
                out["evals"][e["id"]] = prev["evals"][e["id"]]
            out["skills"][skill] = dict(prev["skills"][skill], carried_from=a.carry)
            continue
        for e in evs:
            out["evals"][e["id"]] = {"skill": skill, "name": e["name"], "prompt": e["prompt"], a.config: eval_block(round_dir, e, a.config)}
        blocks = [out["evals"][e["id"]][a.config] for e in evs]
        p, t = sum(b["pass_instances"] for b in blocks), sum(b["total_instances"] for b in blocks)
        gate_checks = [c for b in blocks for c in b["checks"]]
        d8, cap = dim8(p / t if t else 0, tally[skill])
        j = judges(round_dir, skill)
        scores = {**j["median_scores"], "8": d8}
        out["skills"][skill] = {"check_pass_rate": round(p / t, 3), "checks_passed": p, "checks_total": t,
                                "gate_checks_passed": sum(1 for c in gate_checks if c["gate_pass"]), "gate_checks_total": len(gate_checks),
                                "blind": tally[skill], "dim8": d8, "dim8_cap": cap, "judges": j,
                                "quality_total": round(sum(scores[d] * WEIGHTS[d] for d in WEIGHTS) / 10, 1)}
    (round_dir / "summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for skill, s in out["skills"].items():
        print(f"{skill}: checks {s['checks_passed']}/{s['checks_total']} blind {s['blind']} total {s['quality_total']}"
              + (f" (carried from {s['carried_from']})" if s.get("carried_from") else ""))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("round")
    ap.add_argument("--key", required=True)
    ap.add_argument("--config", default="with_skill")
    ap.add_argument("--carry", help="earlier round whose results a skill keeps when it was not re-run in this round")
    a = ap.parse_args()
    round_dir = ROOT / "evals" / "rounds" / a.round
    key = load(Path(a.key))
    if a.carry:
        return carry_forward(a, round_dir, key)
    configs = sorted({p.name for p in round_dir.glob("*/*") if p.is_dir() and p.parent.name != "blind" and p.name != "judges"})
    out = {"round": a.round, "evals": {}, "skills": {}}
    for ev in EVALS:
        out["evals"][ev["id"]] = {"skill": ev["skill"], "name": ev["name"], "prompt": ev["prompt"],
                                  **{cfg: eval_block(round_dir, ev, cfg) for cfg in configs
                                     if (round_dir / ev["id"] / cfg).is_dir()}}
    tally = blind_tally(round_dir, key, a.config)
    for skill in SKILLS:
        evs = [out["evals"][e["id"]] for e in EVALS if e["skill"] == skill]
        p = sum(e[a.config]["pass_instances"] for e in evs)
        t = sum(e[a.config]["total_instances"] for e in evs)
        gate_checks = [c for e in evs for c in e[a.config]["checks"]]
        d8, cap = dim8(p / t if t else 0, tally[skill])
        j = judges(round_dir, skill)
        total = None
        if j:
            scores = {**{k: v for k, v in j["median_scores"].items()}, "8": d8}
            total = round(sum(scores[d] * WEIGHTS[d] for d in WEIGHTS) / 10, 1)
        out["skills"][skill] = {"check_pass_rate": round(p / t, 3) if t else None, "checks_passed": p, "checks_total": t,
                                "gate_checks_passed": sum(1 for c in gate_checks if c["gate_pass"]), "gate_checks_total": len(gate_checks),
                                "blind": tally[skill], "dim8": d8, "dim8_cap": cap, "judges": j, "quality_total": total}
    (round_dir / "summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for skill, s in out["skills"].items():
        print(f"{skill}: checks {s['checks_passed']}/{s['checks_total']} gate {s['gate_checks_passed']}/{s['gate_checks_total']} "
              f"blind {s['blind']} dim8 {s['dim8']} ({s['dim8_cap']}) total {s['quality_total']}")
    for ev_id, e in out["evals"].items():
        row = "  ".join(f"{cfg}: {b['pass_instances']}/{b['total_instances']} {b['median_seconds']}s {b['median_tool_calls']}calls"
                        for cfg, b in e.items() if isinstance(b, dict) and "checks" in b)
        print(f"  {ev_id}  {row}")


if __name__ == "__main__":
    main()
