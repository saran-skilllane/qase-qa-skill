#!/usr/bin/env python3
"""Build one upload-ready zip per skill (for Claude Desktop / claude.ai: Settings > Capabilities > Skills > Upload skill).

Each zip has the skill folder at its root (qase-testcase/SKILL.md, ...), which is the layout Claude expects.
Secrets and caches (.env, __pycache__, *.pyc, .DS_Store) are never included. Standard library only.

  python tools/build_skill_zips.py              -> dist/qase-testcase.zip, dist/qase-create-test-run.zip
  python tools/build_skill_zips.py --out /tmp/x
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"__pycache__", ".git", ".pytest_cache", ".venv", "out"}
SKIP_NAMES = {".DS_Store", ".env"}


def skills(root: Path = ROOT):
    return sorted(p.parent for p in root.glob("*/SKILL.md"))


def frontmatter_name(skill_md: Path) -> str:
    m = re.match(r"---\s*\n(.*?)\n---", skill_md.read_text(encoding="utf-8"), re.S)
    n = re.search(r"^name:\s*(\S+)\s*$", m.group(1), re.M) if m else None
    return n.group(1) if n else ""


def wanted(path: Path) -> bool:
    if any(part in SKIP_DIRS for part in path.parts):
        return False
    return path.name not in SKIP_NAMES and not path.name.startswith(".env") and path.suffix != ".pyc"


def build(skill: Path, out_dir: Path) -> Path:
    name = frontmatter_name(skill / "SKILL.md")
    if name != skill.name:
        raise SystemExit(f"{skill.name}: SKILL.md says name '{name}'; the folder name and the skill name must be equal")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{skill.name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(skill.rglob("*")):
            rel = f.relative_to(skill)
            if f.is_file() and wanted(rel):
                z.write(f, f"{skill.name}/{rel.as_posix()}")
    return target


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "dist", help="output folder (default: dist)")
    args = ap.parse_args(argv)
    found = skills()
    if not found:
        raise SystemExit("No skill folder (folder with SKILL.md) found")
    for s in found:
        z = build(s, args.out)
        with zipfile.ZipFile(z) as zf:
            print(f"{z}  ({len(zf.namelist())} files, {z.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
