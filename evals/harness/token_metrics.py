"""Static context cost of each skill version: tokens = bytes / 4 (same convention as the Helix page).

  python3 evals/harness/token_metrics.py <skill-root> [<skill-root> ...]   # e.g. evals/snapshots/baseline .

Prints JSON: per skill the description (always loaded), SKILL.md (read every time the skill runs),
each reference file (read only when SKILL.md sends the agent there) and the scripts (run, not read).
"""
import json
import re
import sys
from pathlib import Path

SKILLS = ["qase-testcase", "qase-create-test-run"]


def toks(n_bytes: int) -> int:
    return round(n_bytes / 4)


def measure(root: Path) -> dict:
    out = {}
    for name in SKILLS:
        d = root / name
        text = (d / "SKILL.md").read_text(encoding="utf-8")
        desc = re.search(r"^description:\s*(.+)$", text, re.MULTILINE).group(1).strip()
        refs = {p.name: toks(p.stat().st_size) for p in sorted((d / "references").glob("*.md"))}
        scripts = sum(p.stat().st_size for p in (d / "scripts").glob("*.py"))
        out[name] = {
            "description_chars": len(desc),
            "description_bytes": len(desc.encode("utf-8")),
            "description_tokens": toks(len(desc.encode("utf-8"))),
            "skill_md_lines": text.count("\n") + 1,
            "skill_md_tokens": toks(len(text.encode("utf-8"))),
            "references_tokens": refs,
            "references_total_tokens": sum(refs.values()),
            "scripts_tokens_not_loaded": toks(scripts),
        }
    return out


if __name__ == "__main__":
    print(json.dumps({arg: measure(Path(arg)) for arg in sys.argv[1:]}, indent=1))
