"""Record a finished run's usage from its task notification.

  python3 evals/harness/timing.py <round> <eval> <config> <run> <tokens> <tool_uses> <duration_ms>
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
rnd, ev, cfg, run, tokens, tools, ms = sys.argv[1:8]
out = ROOT / "evals" / "rounds" / rnd / ev / cfg / run / "timing.json"
out.write_text(json.dumps({"total_tokens": int(tokens), "tool_uses": int(tools), "duration_ms": int(ms),
                           "total_duration_seconds": round(int(ms) / 1000, 1)}, indent=1), encoding="utf-8")
print(out.relative_to(ROOT))
