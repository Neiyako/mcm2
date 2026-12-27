#!/usr/bin/env python3
"""Install MCM 2.0 skills into an OpenClaw workspace skills directory."""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "skills"


def frontmatter_name(text: str) -> str:
    m = re.search(r"^name:\s*(\S+)", text, re.M)
    return m.group(1) if m else ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default=str(Path.home() / ".openclaw" / "workspace" / "skills" / "mcm"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    target = Path(args.target).expanduser()
    installed = []
    for d in sorted(SRC.glob("MCM-*")):
        f = d / "SKILL.md"
        if not f.exists():
            continue
        name = d.name.lower()
        if frontmatter_name(f.read_text(encoding="utf-8")) != name:
            raise SystemExit(f"frontmatter name mismatch: {d}")
        dst = target / name
        installed.append({"name": name, "dst": str(dst)})
        if not args.dry_run:
            if dst.exists():
                shutil.rmtree(dst)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(d, dst)
    print(json.dumps({"target": str(target), "count": len(installed), "dry_run": args.dry_run,
                      "skills": installed}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
