"""Replace local absolute paths in recorded evaluation text with neutral placeholders before committing.

  python3 evals/harness/redact_paths.py

The repo root becomes <repo>, temp/scratch folders become <tmp>, any other home folder becomes <home>.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RULES = [
    (re.compile(re.escape(str(ROOT))), "<repo>"),
    (re.compile(r"/private/tmp/[^\s`'\")\]]+|/tmp/claude-[^\s`'\")\]]+"), "<tmp>"),
    (re.compile(r"/(?:Users|home)/[A-Za-z][\w.-]*"), "<home>"),
    (re.compile(r"\b" + re.escape(Path.home().name) + r"\b"), "<user>"),
]

changed = 0
for p in (ROOT / "evals").rglob("*"):
    if not p.is_file() or p.suffix not in {".md", ".json", ".txt", ".csv", ".html"} or "/work/" in str(p):
        continue
    old = p.read_text(encoding="utf-8", errors="ignore")
    new = old
    for rx, repl in RULES:
        new = rx.sub(repl, new)
    if new != old:
        p.write_text(new, encoding="utf-8")
        changed += 1
print(f"{changed} file(s) redacted")
