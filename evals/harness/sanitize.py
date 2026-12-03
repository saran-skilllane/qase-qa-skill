"""Redact long hex strings (hashes, tokens) from a round's text output so tests/test_skill.py's token scan stays strict.

  python3 evals/harness/sanitize.py <round>
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HEX = re.compile(r"\b[0-9a-f]{40,}\b")

n = 0
for p in (ROOT / "evals" / "rounds" / sys.argv[1]).rglob("*"):
    if p.is_file() and p.suffix in {".py", ".md", ".json", ".txt", ".csv", ".yml"}:
        old = p.read_text(encoding="utf-8", errors="ignore")
        new = HEX.sub("<hex-redacted>", old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            n += 1
            print("redacted", p.relative_to(ROOT))
print(f"{n} file(s) changed")
