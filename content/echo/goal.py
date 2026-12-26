"""目标解析：docs/*.yaml 的概念地图 → 可解析的声明名 → branch.json。

三个入口：undergrad（课程）、overview（领域）、1000/100（名定理）。
解析 = 跑一次 depth-0 探针：环境里找不到的名字会被标成 unresolved（文档漂移的活证据）。
"""

from __future__ import annotations

import datetime as _dt
import json
import re
from pathlib import Path

from . import config, docs, ilean, probe


def _now() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def entries(source: str, section: str | None = None, group: str | None = None) -> list[dict]:
    index = docs.load_docs_index()
    pool = index.get(source, [])
    out = []
    for e in pool:
        if section and section.lower() not in (e.get("area") or "").lower():
            continue
        if group and group.lower() not in (e.get("group") or "").lower():
            continue
        out.append(e)
    return out


def resolve(decls: list[str]) -> tuple[list[str], list[str]]:
    """跑 depth-0 探针，返回 (resolved, unresolved)。"""
    details = resolve_details(decls)
    return [n for n, m in details if m], [n for n, m in details if not m]


def resolve_details(decls: list[str]) -> list[tuple[str, str | None]]:
    """跑 depth-0 探针，返回 [(声明名, 模块 或 None)]。"""
    decls = [d for d in dict.fromkeys(decls) if d]
    if not decls:
        return []
    d = probe.run_probe(decls, depth=0, max_nodes=len(decls) + 20)
    found = {n["name"]: n["module"] for n in d["nodes"]}
    return [(x, found.get(x)) for x in decls]


def write_branch(pack: str, targets: list[str], depth: str, source: dict, title: str | None = None,
                 base_modules: list[str] | None = None, area: str | None = None,
                 modules: list[str] | None = None) -> Path:
    base = config.pack_dir(pack)
    base.mkdir(parents=True, exist_ok=True)
    if modules is None:
        modules = sorted({m for _, m in resolve_details(targets) if m})
    prefixes = [f"Mathlib.{area}"] if area else []
    branch = {
        "id": pack,
        "source": {"kind": source.get("kind"), "id": source.get("id"),
                   "area": area or source.get("area")},
        "select": {"modules": modules, "candidate_prefixes": prefixes, "exclude": []},
        "base": {"mode": "import_closure", "freeze": base_modules or []},
        "meta": {
            "nl": title or f"按 {source.get('kind')} 选出的目标",
            "level": "undergrad-2",
            "lang": "zh",
            "targets": targets,
            "depth": depth,
            "created_at": _now(),
            "status": "draft",
        },
    }
    p = base / "branch.json"
    p.write_text(json.dumps(branch, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def branch_targets(pack: str) -> list[str]:
    from . import branch_spec
    return branch_spec.targets(pack)


def _source_decls_full(path: Path) -> list[str]:
    """从源码解析声明全名：跟踪 namespace / section / end 栈。"""
    ns: list[str | None] = []
    out: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").split("\n"):
        s = line.strip()
        m = re.match(r"^namespace\s+(\S+)", s)
        if m:
            ns.append(m.group(1))
            continue
        if re.match(r"^section\b", s):
            ns.append(None)
            continue
        if re.match(r"^end\b", s):
            if ns:
                ns.pop()
            continue
        d = docs.DECL_RE.match(line)
        if d:
            name = d.group("kind") and line[d.end() :].strip().split()[0].split("(")[0].strip()
            if not name:
                continue
            prefix = [x for x in ns if x]
            out.append(".".join(prefix + [name]) if prefix else name)
    return out


def module_decls(module: str) -> list[str]:
    """模块的声明全名：优先源码（带命名空间），缺失时退回 .ilean 的键。"""
    p = config.module_to_file(module)
    if p is not None:
        names = _source_decls_full(p)
        if names:
            return names
    d = ilean.load(module)
    if d:
        return list((d.get("decls") or {}).keys())
    return []


def area_targets(area: str, max_targets: int = 20) -> tuple[list[str], list[str]]:
    """area（Mathlib.XXX）内、被 overview/undergrad 收录的概念声明当目标。"""
    idx = docs.load_docs_index()
    decls = [
        e["decl"] for e in (idx.get("overview", []) + idx.get("undergrad", []))
        if e.get("decl") and "://" not in e["decl"] and "/" not in e["decl"] and " " not in e["decl"]
    ]
    details = resolve_details(decls)
    prefix = f"Mathlib.{area}"
    keep = [n for n, m in details if m and (m == prefix or m.startswith(prefix + "."))]
    return keep[:max_targets], [n for n, m in details if not m]


def module_targets(modules: list[str], max_targets: int = 30) -> tuple[list[str], list[str]]:
    """模块当上截断：取模块里的定义/结构/类（+ bullet 命中项）当种子。

    不取全部定理：MeasureSpaceDef 有 68 条声明，全取会把「学到哪」变成「背完 API」。
    """
    names: list[str] = []
    for m in modules:
        names.extend(module_decls(m))
    names = [n for n in dict.fromkeys(names) if n]
    if not names:
        return [], []
    d = probe.run_probe(names, depth=0, max_nodes=len(names) + 20)
    nodes = {n["name"]: n for n in d["nodes"]}
    picks = [
        n for n in names
        if n in nodes and nodes[n]["kind"] in ("def", "inductive")
        and not nodes[n].get("isInstance")
    ]
    # bullet 命中：模块文档里写了名字的主结果，补进种子
    for m in modules:
        p = config.module_to_file(m)
        if p is None:
            continue
        md = docs.module_doc(p)
        if not md:
            continue
        for line in p.read_text(encoding="utf-8", errors="replace").split("\n"):
            mm = re.match(r"^\* `([^`]+)`", line.strip())
            if not mm:
                continue
            b = mm.group(1)
            hit = next((n for n in names if n == b or n.endswith("." + b)), None)
            if hit and hit not in picks:
                picks.append(hit)
    resolved = [n for n in picks if n in nodes][:max_targets]
    unresolved = [n for n in names if n not in nodes]
    return resolved, unresolved


def thousand_matches(query: str) -> list[dict]:
    index = docs.load_docs_index()
    q = query.lower()
    return [e for e in index.get("thousand", []) if q in (e.get("title") or "").lower() or q in (e.get("id") or "").lower()]
