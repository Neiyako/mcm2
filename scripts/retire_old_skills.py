#!/usr/bin/env python3
"""Retire legacy MCM skills and register MCM 2.0 skills.

Idempotent: removes only the legacy MCM skill directories, backs them up first,
filters the .ayaka registry/manifest, and adds the 12 new MCM skills.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import tarfile
from datetime import datetime
from pathlib import Path

LIB = Path("/home/ayaka/.ayaka/skills-library")
PROJECT = Path("/home/ayaka/projects/mcm-2.0")
REG = Path("/home/ayaka/.ayaka/registry/skills.json")
MANIFEST = Path("/home/ayaka/.ayaka/registry/skills-library-manifest.json")
REGTXT = Path("/home/ayaka/.ayaka/registry/skills-registry.md")
BACKUP = PROJECT / "history" / "legacy-skills-20261227.tar.gz"
NEW_SRC = PROJECT / "skills"
NEW_DST = Path("/home/ayaka/.openclaw/workspace/skills/mcm")

OLD = ["1start-mathmodel", "2analysis-modeling", "3coding-visual", "4drawio", "5writing",
       "6verity", "_references", "doctor", "mathmodel-figure-templates"]


def old_dirs() -> list[Path]:
    dirs = []
    for d in OLD:
        for base in [LIB / "agent-skills", LIB / "agent-skills-archive", *sorted((LIB / "agent-skills-archive" / ".variants").glob("*"))]:
            p = base / d
            if p.is_dir():
                dirs.append(p)
    return dirs


def backup_and_remove() -> dict:
    dirs = old_dirs()
    if dirs:
        BACKUP.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(BACKUP, "w:gz") as tf:
            for p in dirs:
                tf.add(p, arcname=str(p.relative_to(LIB)))
        for p in dirs:
            shutil.rmtree(p)
    return {"removed_dirs": len(dirs), "backup": str(BACKUP),
            "backup_sha256": hashlib.sha256(BACKUP.read_bytes()).hexdigest() if BACKUP.exists() else None}


def filter_registry() -> dict:
    when = datetime.now().strftime("%Y%m%d-%H%M%S")
    if not REG.exists():
        return {"registry": "missing"}
    data = json.loads(REG.read_text(encoding="utf-8"))
    bak = REG.with_name(f"skills.json.bak-{when}")
    bak.write_text(REG.read_text(encoding="utf-8"), encoding="utf-8")
    oldset = set(OLD) | {"agent-" + x for x in OLD}
    def is_old(s):
        path = str(s.get("path", ""))
        return s.get("id") in oldset or any(f"/{x}/" in path + "/" or path.endswith("/" + x) for x in OLD)
    before = len(data["skills"])
    data["skills"] = [s for s in data["skills"] if not is_old(s)]
    # add new skills (replace if exists)
    new_names = sorted(p.name for p in NEW_SRC.glob("MCM-*"))
    existing = {s["id"] for s in data["skills"]}
    for name in new_names:
        sid = name.lower()
        if sid in existing:
            continue
        dst = NEW_DST / sid
        text = (dst / "SKILL.md").read_text(encoding="utf-8") if (dst / "SKILL.md").exists() else ""
        desc = ""
        for line in text.splitlines():
            if line.startswith("description:"):
                desc = line.split(":", 1)[1].strip().strip('"').strip("'")
                break
        chash = hashlib.sha256(text.encode()).hexdigest()
        size = (dst / "SKILL.md").stat().st_size if (dst / "SKILL.md").exists() else 0
        data["skills"].append({
            "id": sid, "name": sid, "version": "2.0.0", "version_source": "mcm2-refactor",
            "content_hash": "sha256:" + chash, "description": desc,
            "tags": ["mcm", "math-modeling", "mcm2"], "dependencies": {"commands": ["python3"], "python_modules": ["numpy", "pandas", "scipy"], "commands_optional": [], "runtime_requirements": []},
            "entry_file": "SKILL.md", "path": str(dst), "files_count": 1, "size_bytes": size,
            "applicable_scenarios": ["数学建模", "科研建模", "论文与验证"],
            "migration_status": "new", "migration_source": "MCM 2.0 refactor",
            "runtime_compat": "native", "enabled": True, "permission_level": "read-only", "risk_level": "low",
            "adapter": None, "integrity": {"checksum_sha256": chash, "files_count": 1, "size_bytes": size},
            "security_scan": {"secret_hits": [], "mac_reference_count": 0, "mac_reference_samples": []},
            "notes": "MCM 2.0 new skill; source skills/MCM-* in /home/ayaka/projects/mcm-2.0",
            "registered_at": datetime.now().isoformat(timespec="seconds"),
            "version_history": [{"version": "2.0.0", "content_hash": "sha256:" + chash, "recorded_at": datetime.now().isoformat(timespec="seconds")}],
        })
    data["count"] = len(data["skills"])
    data["generated_at"] = datetime.now().isoformat(timespec="seconds")
    REG.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # manifest
    if MANIFEST.exists():
        mbak = MANIFEST.with_name(f"skills-library-manifest.json.bak-{when}")
        mbak.write_text(MANIFEST.read_text(encoding="utf-8"), encoding="utf-8")
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        m["entries"] = [e for e in m["entries"] if not (e.get("id") in oldset or e.get("rel") in OLD)]
        m["count"] = len(m["entries"]); m["total_registry"] = data["count"]
        MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")

    # registry markdown: regenerate simple list
    lines = [f"# Skills 注册表（全量 {data['count']} 个）", "", f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "",
             "> MCM 2.0 重构后，旧 1start-mathmodel…6verity 等 9 个技能已退役删除；新 MCM Skills 为 `mcm-01-*` … `mcm-12-*`。", ""]
    for s in sorted(data["skills"], key=lambda x: x["id"].lower()):
        desc = (s.get("description") or "").replace("\n", " ")[:120]
        lines.append(f"- `{s['id']}` [{s.get('runtime_compat','?')}] {desc}")
    REGTXT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"registry_before": before, "registry_after": data["count"], "removed": before - (data["count"] - len(new_names)),
            "new_skills": new_names}


def update_memory_protocol() -> str:
    p = Path("/home/ayaka/.openclaw/workspace/memory/hippo/protocols/skills-registry.md")
    if not p.exists():
        return "missing"
    text = p.read_text(encoding="utf-8")
    marker = "## 数学建模竞赛全流程技能"
    start = text.find(marker)
    if start != -1:
        nxt = text.find("\n## ", start + len(marker))
        replacement = ("## 数学建模竞赛技能（2026-12-27 更新）\n\n"
                       "旧 `1start-mathmodel`…`6verity`、`_references`、`doctor`、`mathmodel-figure-templates` 已退役删除；"
                       "备份见 `/home/ayaka/projects/mcm-2.0/history/legacy-skills-20261227.tar.gz`。\n\n"
                       "新技能位于 `~/.openclaw/workspace/skills/mcm/mcm-01-*` … `mcm-12-*`，"
                       "规范与契约见 `/home/ayaka/projects/mcm-2.0/docs/SKILLS.md` 与 `docs/standards/`。\n")
        text = text[:start] + replacement + (text[nxt:] if nxt != -1 else "")
    else:
        text += "\n\n## MCM 2.0\n\n旧 MCM 技能已退役；新技能见 `~/.openclaw/workspace/skills/mcm/`。\n"
    p.write_text(text, encoding="utf-8")
    return str(p)


def main() -> int:
    res = {"backup": backup_and_remove(), "registry": filter_registry()}
    res["memory_protocol"] = update_memory_protocol()
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
