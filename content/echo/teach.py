"""Teaching session core：检索 base/teach、记录问答、查看会话状态。

第 4 步的最小工具。它不假装会教学，只把“教材 + 会话记录”变成可检索状态。
"""

from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path

from . import config, module_lecture


def session_path(pack: str) -> Path:
    return config.pack_dir(pack) / "teaching" / "session.jsonl"


def modules(pack: str) -> list[str]:
    base = module_lecture.root(pack)
    if not base.exists():
        return []
    return sorted(d.name for d in base.iterdir() if d.is_dir())


def search(pack: str, query: str, module: str | None = None, limit: int = 8) -> list[dict]:
    q = query.strip().lower()
    if not q:
        return []
    hits: list[dict] = []
    names = [module] if module else modules(pack)
    for m in names:
        for fname in ("base.md", "teach.md"):
            text = module_lecture.read(pack, m, fname)
            if not text:
                continue
            lines = text.splitlines()
            for i, line in enumerate(lines):
                if q in line.lower():
                    hits.append({
                        "module": m, "file": fname, "line": i + 1,
                        "text": line.strip(),
                    })
                    if len(hits) >= limit:
                        return hits
    return hits


def record(pack: str, question: str, answer: str = "", module: str | None = None,
           tags: list[str] | None = None) -> Path:
    p = session_path(pack)
    p.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "ts": _dt.datetime.now().isoformat(timespec="seconds"),
        "module": module or "",
        "question": question,
        "answer": answer,
        "tags": tags or [],
    }
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return p


def exercises(pack: str, module: str | None = None) -> list[dict]:
    """列出 teach.md 里的 commentary kind=exercise；不判分，只给入口。"""
    names = [module] if module else modules(pack)
    out: list[dict] = []
    for m in names:
        text = module_lecture.read(pack, m, "teach.md")
        if not text:
            continue
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if "kind=exercise" in line:
                body = []
                for x in lines[i + 1:]:
                    if x.strip() == ":::":
                        break
                    body.append(x)
                out.append({"module": m, "line": i + 1, "text": "\n".join(body).strip()})
    return out


def status(pack: str) -> dict:
    p = session_path(pack)
    n = 0
    last = None
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                n += 1
                last = json.loads(line)
    return {"pack": pack, "modules": modules(pack), "session": str(p),
            "records": n, "last": last}
