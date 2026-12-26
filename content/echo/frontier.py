"""基础前沿（frontier）：人工筛选「从哪开始」，不是模块前缀规则。

- 上截断：参考书目录 → 目标集（由 `goal` 写入 branch.goal.targets）；
- 下截断：frontier 显式列出「作为已给语言、不教」的原子，并写理由；
- 算法只负责列出闭包底部候选（`suggest`），决定权在人。
"""

from __future__ import annotations

import collections
import json

from . import branch_spec, build, config


def _branch(pack: str) -> tuple[dict, str]:
    p = config.pack_dir(pack) / "branch.json"
    return json.loads(p.read_text(encoding="utf-8")), str(p)


def _skip(pack: str) -> set[str]:
    sel = branch_spec.load(pack)
    return set(sel["known"]) | set(sel["frontier"])


def suggest(pack: str, limit: int = 30) -> list[dict]:
    atoms_doc = build.load_atoms(pack)
    atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}
    branch, _ = _branch(pack)
    skip = _skip(pack)
    deg = collections.Counter(e["src"] for e in atoms_doc["edges"])
    leaves = [n for n in atoms if deg[n] == 0 and n not in skip]
    leaves.sort(key=lambda n: (-atoms[n]["rank"], n))
    return [
        {"atom": n, "rank": atoms[n]["rank"], "module": atoms[n]["module"],
         "doc_debt": atoms[n]["doc_debt"]}
        for n in leaves[:limit]
    ]


def suggest_groups(pack: str) -> list[dict]:
    """把底部叶子按 mathlib 模块聚合（模块 = 一组对象的实现）。"""
    atoms_doc = build.load_atoms(pack)
    atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}
    branch, _ = _branch(pack)
    skip = _skip(pack)
    deg = collections.Counter(e["src"] for e in atoms_doc["edges"])
    leaves = [n for n in atoms if deg[n] == 0 and n not in skip]

    # 模块 → 该模块里被 undergrad 地图收录的声明数（「本科常见度」的一个代理）
    under_hits: dict[str, int] = collections.Counter()
    from . import docs
    under = docs.load_docs_index().get("undergrad", [])
    for e in under:
        a = atoms.get(e.get("decl"))
        if a:
            under_hits[a["module"]] += 1

    groups: dict[str, list[str]] = collections.defaultdict(list)
    for n in leaves:
        groups[atoms[n]["module"]].append(n)
    out = []
    selected = set(branch_spec.load(pack)["modules"])
    for m, ns in groups.items():
        ns.sort(key=lambda n: (-atoms[n]["rank"], n))
        out.append({
            "module": m,
            "leaves": len(ns),
            "atoms_in_module": sum(1 for a in atoms.values() if a["module"] == m),
            "rank_max": max(atoms[n]["rank"] for n in ns),
            "undergrad_hits": under_hits.get(m, 0),
            "auto_base": m not in selected,
            "debt": sum(1 for n in ns if atoms[n]["doc_debt"]),
            "sample": ns[:3],
        })
    out.sort(key=lambda g: (g["auto_base"], g["undergrad_hits"], -g["leaves"], g["module"]))
    return out


def _frontier(b: dict) -> list[dict]:
    if "select" in b:
        return list((b.setdefault("meta", {})).setdefault("frontier", []))
    return list(b.get("frontier", []))


def _set_frontier(b: dict, fr: list[dict]) -> None:
    if "select" in b:
        b.setdefault("meta", {})["frontier"] = fr
    else:
        b["frontier"] = fr


def add_module(pack: str, module: str, reason: str, leaves_only: bool = True) -> int:
    """把某模块的底部叶子（默认）或全部原子加入 frontier；返回加入数量。"""
    atoms_doc = build.load_atoms(pack)
    atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}
    deg = collections.Counter(e["src"] for e in atoms_doc["edges"])
    targets = [n for n, a in atoms.items()
               if a["module"] == module and (not leaves_only or deg[n] == 0)]
    if not targets:
        return 0
    b, path = _branch(pack)
    fr = {e.get("atom"): e for e in _frontier(b)}
    for n in targets:
        fr[n] = {"atom": n, "reason": reason or f"模块 {module} 的基础部分"}
    _set_frontier(b, list(fr.values()))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=1)
    return len(targets)


def add(pack: str, atom: str, reason: str) -> dict:
    b, path = _branch(pack)
    fr = [e for e in _frontier(b) if e.get("atom") != atom]
    fr.append({"atom": atom, "reason": reason or "人工筛除的基础前置"})
    _set_frontier(b, fr)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=1)
    return fr[-1]


def remove(pack: str, atom: str) -> bool:
    b, path = _branch(pack)
    before = len(_frontier(b))
    fr = [e for e in _frontier(b) if e.get("atom") != atom]
    _set_frontier(b, fr)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=1)
    return len(fr) < before
