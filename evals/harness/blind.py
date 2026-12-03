"""Build blind A/B packets that pair run rN of config X with run rN of config Y for each eval.

  python3 evals/harness/blind.py <round> <config_x> <config_y> <key_path> [--x-round <round>] [--y-round <round>]

Each packet holds only what a judge needs: the user request, the final reply (local paths
redacted) and a plain list of what reached Qase (from the fake server). Execution logs are
left out on purpose so the judge cannot tell which side used the skill. The A/B assignment
is random and written to <key_path>, which must live outside the repo.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_token import mask  # noqa: E402
EVALS = {e["id"]: e for e in json.loads((ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]}
PATH = re.compile(r"(/Users|/private|/tmp)/[^\s`'\")\]]+")


def redact(text: str) -> str:
    text = PATH.sub("<path>", text)
    return re.sub(r"<path>/?(qase-testcase|qase-create-test-run)?", "<path>", text)


def writes_summary(state: dict) -> str:
    lines = []
    for r in state["requests"]:
        if r["m"] not in ("POST", "PATCH"):
            continue
        b = r.get("b", {})
        if r["p"].endswith("/bulk") and "cases" in b:
            detail = "; ".join(c.get("title", "?") for c in b["cases"])
        elif r["p"].endswith("/bulk") and "results" in b:
            detail = "; ".join(f"case {x.get('case_id')}={x.get('status')} comment={json.dumps(x.get('comment', ''), ensure_ascii=False)}"
                               for x in b["results"])
        else:
            detail = json.dumps({k: v for k, v in b.items() if k in ("title", "cases", "status", "case_id", "comment", "parent_id")},
                                ensure_ascii=False)
        lines.append(f"- {r['m']} {r['p']}: {detail}")
    return "\n".join(lines) if lines else "(nothing was written to Qase)"


def packet(run: Path) -> str:
    final = (run / "final_response.md").read_text(encoding="utf-8") if (run / "final_response.md").is_file() else "(no reply saved)"
    state = json.loads((run / "qase_state.json").read_text(encoding="utf-8"))
    return f"## Reply to the user\n\n{redact(final)}\n\n## What actually reached Qase (server log)\n\n{writes_summary(state)}\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("round")
    ap.add_argument("x")
    ap.add_argument("y")
    ap.add_argument("key")
    ap.add_argument("--x-round")
    ap.add_argument("--y-round")
    a = ap.parse_args()
    rounds = ROOT / "evals" / "rounds"
    out_root = rounds / a.round / "blind"
    key = {}
    rng = random.Random()
    for ev_id, ev in EVALS.items():
        for n in (1, 2, 3):
            rx = rounds / (a.x_round or a.round) / ev_id / a.x / f"r{n}"
            ry = rounds / (a.y_round or a.round) / ev_id / a.y / f"r{n}"
            if not (rx / "qase_state.json").is_file() or not (ry / "qase_state.json").is_file():
                continue
            sides = [(a.x, rx), (a.y, ry)]
            rng.shuffle(sides)
            d = out_root / ev_id / f"pair{n}"
            d.mkdir(parents=True, exist_ok=True)
            (d / "request.md").write_text(mask(ev["prompt"]) + "\n", encoding="utf-8")
            (d / "A.md").write_text(packet(sides[0][1]), encoding="utf-8")
            (d / "B.md").write_text(packet(sides[1][1]), encoding="utf-8")
            key[f"{ev_id}/pair{n}"] = {"A": sides[0][0], "B": sides[1][0]}
    Path(a.key).write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"{len(key)} blind pairs under {out_root}; key at {a.key}")


if __name__ == "__main__":
    main()
