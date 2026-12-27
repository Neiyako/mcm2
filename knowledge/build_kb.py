#!/usr/bin/env python3
"""Build the MCM 2.0 SQLite knowledge base from trusted seed files."""
from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

from seed.content_core import ALGORITHMS, DATASETS, FAILURES, FOUNDATIONS, NOW, RELATIONS
from seed.content_models import MODEL_FIELDS, MODELS

ROOT = Path(__file__).resolve().parent
DB = ROOT / "mcm_knowledge.db"


def _entry(eid: str, kind: str, name: str, domain: str, summary: str, body_md: str,
           structured: dict, status: str, confidence: str, source: str) -> tuple:
    return (eid, kind, name, domain, summary, body_md,
            json.dumps(structured, ensure_ascii=False), status, confidence, source, NOW, NOW)


def build(db_path: Path = DB) -> dict:
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    entries = []

    for f in FOUNDATIONS:
        entries.append(_entry(f["id"], "foundation", f["name"], f["domain"], f["summary"],
                              f["body_md"], f["structured"], "documented", "high", "MCM 2.0 curated"))
    for a in ALGORITHMS:
        entries.append(_entry(a["id"], "algorithm", a["name"], "算法与计算工具", a["summary"],
                              f"**复杂度**: {a['complexity']}\n\n**实现**: `{a['impl']}`",
                              {"complexity": a["complexity"], "implementation": a["impl"]},
                              a["status"], "high", "MCM 2.0 curated"))
    for m in MODELS:
        entries.append(_entry(m["id"], "model", m["name"], m["domain"], m["summary"],
                              m["body_md"], m["structured"], m["status"], m["confidence"], m["source"]))
    for f in FAILURES:
        entries.append(_entry(f["id"], "failure", f["name"], "失败案例", f["summary"],
                              f"**教训**: {f['lesson']}\n\n**来源**: {f['source']}",
                              {"lesson": f["lesson"], "source": f["source"]}, "documented", "high", f["source"]))
    for d in DATASETS:
        entries.append(_entry(d["id"], "dataset", d["name"], "数据集", d["summary"],
                              f"**来源**: {d['source']}\n\n**状态**: {d['status']}\n\n**备注**: {d['notes']}",
                              {k: v for k, v in d.items() if k not in {"summary"}},
                              "documented", "high" if d["status"] != "public_remote" else "medium", d["source"]))

    # Verified references
    refs_path = ROOT / "seed" / "references_verified.json"
    n_ref = 0
    if refs_path.exists():
        for r in json.loads(refs_path.read_text(encoding="utf-8")):
            if not r.get("verified"):
                continue
            eid = "paper." + r["key"]
            title = r.get("title") or r.get("doi")
            authors = ", ".join(r.get("authors", [])[:4])
            year = r.get("year", "")
            venue = r.get("venue", "")
            body = (f"**Authors**: {authors}\n\n**Year**: {year}\n\n**Venue**: {venue}\n\n"
                    f"**DOI**: [{r['doi']}](https://doi.org/{r['doi']})\n\n"
                    f"**Verification**: Crossref API, verified={r['verified']}\n")
            structured = {
                "authors": r.get("authors", []), "year": year, "venue": venue,
                "doi": r.get("doi"), "verified": r.get("verified"), "verification_source": r.get("source"),
                "type": r.get("type", ""),
            }
            entries.append(_entry(eid, "paper", title, "论文与文献", venue or title, body,
                                  structured, "verified", "high", f"Crossref DOI {r['doi']}"))
            n_ref += 1

    conn.executemany(
        "INSERT INTO entries(id,kind,name,domain,summary,body_md,structured_json,status,confidence,source,created_at,updated_at)"
        " VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", entries
    )
    conn.executemany("INSERT INTO relations(src,dst,relation,note) VALUES(?,?,?,?)",
                     [(r["src"], r["dst"], r["relation"], r.get("note", "")) for r in RELATIONS])

    inv_path = ROOT.parent / "history" / "asset_inventory.json"
    if inv_path.exists():
        inv = json.loads(inv_path.read_text(encoding="utf-8"))
        rows = [
            ("asset.cwsim", "E-2026-CWS 归档", "history/extracted/Downloads/cwsim_mcm_20261109", "archive", "retained_readonly", "题面+数据+参考；压力测试来源"),
            ("asset.mcmtools", "MCMtools 归档", "history/extracted/Desktop/MCMtools", "archive", "retained_readonly", "101 模板/62 py/23 tests；仅迁移机制"),
            ("asset.old_skills", "旧 MCM Skills", "/home/ayaka/.ayaka/skills-library/agent-skills", "skills", "retired", "418 文件；已备份为 history/legacy-skills-20261227.tar.gz 并退役"),
        ]
        conn.executemany("INSERT INTO assets(id,name,path,kind,status,notes) VALUES(?,?,?,?,?,?)", rows)

    conn.execute("INSERT INTO entries_fts(id,name,summary,body_md) SELECT id,name,summary,body_md FROM entries")
    conn.commit()

    # integrity checks
    missing_fields = []
    for m in MODELS:
        for f in MODEL_FIELDS:
            if f not in m["structured"] or not str(m["structured"][f]).strip():
                missing_fields.append(f"{m['id']}.{f}")
    counts = dict(conn.execute("SELECT kind, COUNT(*) FROM entries GROUP BY kind").fetchall())
    conn.close()

    # index markdown
    lines = ["# MCM 2.0 知识库索引", "", f"生成时间：{NOW}", ""]
    for kind in ["foundation", "model", "algorithm", "paper", "dataset", "failure"]:
        lines.append(f"## {kind} ({counts.get(kind, 0)})")
        for e in entries:
            if e[1] == kind:
                lines.append(f"- `{e[0]}` {e[2]} — {e[4]}")
        lines.append("")
    (ROOT / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")
    return {"db": str(db_path), "counts": counts, "total": len(entries), "n_refs": n_ref,
            "missing_model_fields": missing_fields, "relations": len(RELATIONS)}


def search(q: str, limit: int = 5, db_path: Path = DB) -> list[dict]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    # FTS for latin tokens; LIKE fallback for CJK / substring
    rows = conn.execute(
        "SELECT id,kind,name,summary FROM entries WHERE id IN "
        "(SELECT id FROM entries_fts WHERE entries_fts MATCH ? LIMIT ?)", (q, limit)
    ).fetchall()
    like = f"%{q}%"
    extra = conn.execute(
        "SELECT id,kind,name,summary FROM entries WHERE id LIKE ? OR name LIKE ? OR summary LIKE ? OR body_md LIKE ? LIMIT ?",
        (like, like, like, like, limit)).fetchall()
    seen = {r["id"] for r in rows}
    rows = list(rows) + [r for r in extra if r["id"] not in seen]
    rows = rows[:limit]
    conn.close()
    return [dict(r) for r in rows]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(DB))
    ap.add_argument("--query")
    args = ap.parse_args()
    if args.query:
        for r in search(args.query, db_path=Path(args.db)):
            print(f"[{r['kind']}] {r['id']} — {r['name']}: {r['summary']}")
        return 0
    res = build(Path(args.db))
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if not res["missing_model_fields"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
