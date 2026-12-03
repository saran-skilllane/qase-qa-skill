"""Set up and serve one evaluation round, fully offline.

  python3 evals/harness/round.py setup <round> --configs with_skill,without_skill --runs 3 [--evals tc1,run2]
  python3 evals/harness/round.py serve <round>      # keep running in the background while the round runs

`setup` makes evals/rounds/<round>/<eval>/<config>/r<n>/work/ with the eval's input files.
`serve` starts one seeded fake Qase per run directory, writes that run's work/.env
(fake token + QASE_API_BASE pointing at its own fake server) and dumps the fake server
state to <run>/qase_state.json every second, so grading reads what really reached "Qase".
"""
from __future__ import annotations

import argparse
import json
import shutil
import socket
import sys
import time
from pathlib import Path

# HTTPServer.server_bind calls socket.getfqdn(), a reverse-DNS lookup that stalls on some macOS networks.
socket.getfqdn = lambda name="": name or "localhost"

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from fake_qase import FakeQase  # noqa: E402

EVALS = json.loads((ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]
INPUTS = ROOT / "evals" / "inputs"
FAKE_TOKEN = "fake-eval-token"


def seed(fake: FakeQase, kind: str) -> None:
    if kind == "tc":
        fake.suites = [{"id": 1, "title": "WEB", "parent_id": None},
                       {"id": 2, "title": "Login", "parent_id": 1}]
        fake.cases = [{"id": 1, "title": "Login with valid credentials", "suite_id": 2,
                       "description": "Original ID: TC_001\nModule: Login"}]
        return
    fake.suites = [{"id": 1, "title": "WEB", "parent_id": None},
                   {"id": 2, "title": "Login", "parent_id": 1},
                   {"id": 3, "title": "Profile", "parent_id": 1}]
    fake.cases = [{"id": 1, "title": "Login with valid credentials", "suite_id": 2},
                  {"id": 2, "title": "Login with wrong password", "suite_id": 2},
                  {"id": 3, "title": "Login with empty fields", "suite_id": 2},
                  {"id": 5, "title": "Update display name", "suite_id": 3}]
    if kind == "run-partial":
        fake.runs = [{"id": 501, "title": "Regression Test Run Dec 2026", "cases": [1, 2, 3, 5]}]
        fake.results = [
            {"case_id": 1, "status": "passed", "comment": "[Test Result](https://example.com/results/session-001)", "run_id": 501},
            {"case_id": 2, "status": "failed", "comment": "[Test Result](https://example.com/results/session-002)", "run_id": 501},
        ]


def run_dirs(round_dir: Path):
    return sorted(p for p in round_dir.glob("*/*/r*") if (p / "work").is_dir())


def setup(args) -> None:
    round_dir = ROOT / "evals" / "rounds" / args.round
    wanted = set(args.evals.split(",")) if args.evals else None
    for ev in EVALS:
        if wanted and ev["id"] not in wanted:
            continue
        for cfg in args.configs.split(","):
            for n in range(1, args.runs + 1):
                work = round_dir / ev["id"] / cfg / f"r{n}" / "work"
                if work.exists():
                    sys.exit(f"{work} already exists; pick a new round name")
                work.mkdir(parents=True)
                for item in ev["inputs"]:
                    src = INPUTS / item.rstrip("/")
                    if src.is_dir():
                        shutil.copytree(src, work / src.name)
                    else:
                        shutil.copy2(src, work / src.name)
    print(f"set up {len(run_dirs(round_dir))} run directories under {round_dir}")


def serve(args) -> None:
    round_dir = ROOT / "evals" / "rounds" / args.round
    by_id = {e["id"]: e for e in EVALS}
    fakes = []
    for run in run_dirs(round_dir):
        ev = by_id[run.parts[-3]]
        fake = FakeQase(project="MAP")
        seed(fake, ev["seed"])
        base = fake.start()
        (run / "work" / ".env").write_text(f"QASE_API_TOKEN={FAKE_TOKEN}\nQASE_API_BASE={base}\n", encoding="utf-8")
        fakes.append((run, fake))
    (round_dir / "serving.json").write_text(json.dumps({"runs": len(fakes), "started": time.time()}), encoding="utf-8")
    print(f"serving {len(fakes)} fake Qase servers for round {args.round}", flush=True)
    while True:
        for run, fake in fakes:
            state = {"requests": fake.requests, "token_seen": sorted(set(fake.token_seen)),
                     "suites": fake.suites, "cases": fake.cases, "runs": fake.runs, "results": fake.results}
            (run / "qase_state.json").write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
        time.sleep(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup")
    s.add_argument("round")
    s.add_argument("--configs", default="with_skill,without_skill")
    s.add_argument("--runs", type=int, default=3)
    s.add_argument("--evals")
    v = sub.add_parser("serve")
    v.add_argument("round")
    args = ap.parse_args()
    setup(args) if args.cmd == "setup" else serve(args)


if __name__ == "__main__":
    main()
