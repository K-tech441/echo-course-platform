"""Segment source-index：把 lesson/source cluster 变成可计算的位置/角色索引。

节点 = 源码聚合（当前用 `lessons.json` 的 cluster 作为 segment），**不是教学单元边界**。
`unit` 可以覆盖多个节点，也可以只覆盖一个节点的一部分；`segment_ids` 只是可选证据。
"""

from __future__ import annotations

import collections
import json
from pathlib import Path

from . import config, decl_index

PRIMARY_KINDS = {
    "def", "abbrev", "irreducible_def", "structure", "class",
    "inductive", "axiom", "opaque",
}
API_KINDS = {"theorem", "lemma", "instance", "example"}
UTILITY_KINDS = {
    "open", "universe", "variable", "variables", "notation", "attribute",
    "set_option", "section", "namespace", "end", "local", "scoped",
}


def _node_role(primary_count: int, content_atoms: int, downstream: int,
               cross_module: int, api_ratio: float) -> str:
    if cross_module > 0 and primary_count == 0:
        return "bridge"
    if primary_count > 0 and (content_atoms > 0 or downstream > 0):
        return "core"
    if primary_count > 0:
        return "local"
    if downstream > 0:
        return "api"
    return "support"


def _decl_line(d: dict) -> int | None:
    line = d.get("source_block")
    if isinstance(line, int):
        return line
    cmd = d.get("cmd") or []
    if cmd:
        first = cmd[0]
        if isinstance(first, (list, tuple)):
            return int(first[0]) + 1
        return int(first) + 1
    return None


def build(pack: str) -> dict:
    base = config.pack_dir(pack)
    lessons = json.loads((base / "lessons.json").read_text(encoding="utf-8"))["lessons"]
    atoms_doc = json.loads((base / "atoms.json").read_text(encoding="utf-8"))
    atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}
    decl_doc = decl_index.load(pack)
    decls_by_block: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
    decls_by_module: dict[str, list[dict]] = collections.defaultdict(list)
    if decl_doc:
        for d in decl_doc["decls"].values():
            decls_by_module[d["module"]].append(d)
            if d.get("block_id"):
                decls_by_block[(d["module"], d["block_id"])].append(d)

    # 每个 module 内的源码顺序
    by_module: dict[str, list[dict]] = collections.defaultdict(list)
    for l in lessons:
        by_module[l["module"]].append(l)
    for ms in by_module.values():
        ms.sort(key=lambda x: (x.get("start") or 0, x.get("end") or 0))

    nodes: dict[str, dict] = {}
    edges: list[dict] = []
    # 每个声明只归一个节点：选包含该行的最窄 lesson
    node_decls: dict[str, list[dict]] = collections.defaultdict(list)
    for module, ms in by_module.items():
        for d in decls_by_module.get(module, []):
            line = _decl_line(d)
            if line is None:
                continue
            cand = [l for l in ms if (l.get("start") or 0) <= line <= (l.get("end") or 10**9)]
            if not cand:
                continue
            best = min(cand, key=lambda l: ((l.get("end") or 0) - (l.get("start") or 0),
                                            l.get("start") or 0))
            node_decls[best["id"]].append(d)
    for module, ms in by_module.items():
        for i, l in enumerate(ms):
            covered_blocks = [b.get("block_id") for b in l.get("blocks", []) if b.get("block_id")]
            content_atoms = list(l.get("atoms") or [])
            own_decls = list(node_decls.get(l["id"], []))
            own_decls = list({d["key"]: d for d in own_decls}.values())
            own_keys = {d["key"] for d in own_decls}
            if own_decls:
                live = [d for d in own_decls if not d.get("generated")]
                primary_count = sum(1 for d in live if d["kind"] in PRIMARY_KINDS)
                api_count = sum(1 for d in live if d["kind"] in API_KINDS)
                total = max(1, sum(1 for d in live if d["kind"] not in UTILITY_KINDS))
                api_ratio = api_count / total
                downstream_sources = set()
                cross_module = 0
                for d in own_decls:
                    for src in d.get("used_by", []):
                        if src in own_keys:
                            continue
                        downstream_sources.add(src)
                        sd = (decl_doc or {}).get("decls", {}).get(src)
                        if sd and sd.get("module") != module:
                            cross_module += 1
                downstream = len(downstream_sources)
            else:
                kinds = collections.Counter(b.get("kind") for b in l.get("blocks", []))
                primary_count = sum(kinds[k] for k in PRIMARY_KINDS)
                api_count = sum(kinds[k] for k in API_KINDS)
                total = max(1, sum(n for k, n in kinds.items() if k not in UTILITY_KINDS))
                api_ratio = api_count / total
                downstream = 0
                cross_module = 0
                for a in l.get("atoms") or []:
                    x = atoms.get(a)
                    if x:
                        downstream += int((x.get("downstream") or {}).get("count") or 0)

            role = _node_role(primary_count, len(l.get("atoms") or []), downstream,
                              cross_module, api_ratio)
            node = {
                "id": l["id"],
                "module": module,
                "module_title": l.get("module_title"),
                "title": l.get("title"),
                "section": l.get("section"),
                "source_role": l.get("role"),
                "start": l.get("start"),
                "end": l.get("end"),
                "order": i,
                "primary": l.get("primary"),
                "atoms": content_atoms,
                "covered_blocks": covered_blocks,
                "decl_keys": sorted(own_keys),
                "features": {
                    "decl_count": len(own_decls),
                    "primary_count": primary_count,
                    "content_atoms": len(content_atoms),
                    "api_count": api_count,
                    "api_ratio": round(api_ratio, 3),
                    "downstream": downstream,
                    "cross_module": cross_module,
                },
                "role": role,
                "main_path": role == "core",
            }
            nodes[node["id"]] = node
            if i > 0:
                edges.append({"kind": "next", "src": ms[i - 1]["id"], "dst": node["id"]})
            if l.get("section"):
                edges.append({"kind": "section", "src": node["id"], "dst": l["section"]})
            edges.append({"kind": "part_of", "src": node["id"], "dst": module})

    # 依赖边：全声明 refs_out → 节点；再补 content atom 的 A/B 边
    decl_to_node = {}
    for n in nodes.values():
        for k in n.get("decl_keys", []):
            decl_to_node[k] = n["id"]
    seen_edges = set()
    if decl_doc:
        for n in nodes.values():
            for k in n.get("decl_keys", []):
                d = decl_doc["decls"].get(k)
                if not d:
                    continue
                for r in d.get("refs_out", []):
                    target = decl_to_node.get(r.get("dst"))
                    if target and target != n["id"]:
                        key = (target, n["id"])
                        if key not in seen_edges:
                            seen_edges.add(key)
                            edges.append({"kind": "prereq", "src": target, "dst": n["id"]})
    atom_to_node = {}
    for n in nodes.values():
        for a in n["atoms"]:
            atom_to_node[a] = n["id"]
    for n in nodes.values():
        for a in n["atoms"]:
            x = atoms.get(a)
            if not x:
                continue
            for p in x.get("prereqs", []):
                dep = p.get("atom")
                src = atom_to_node.get(dep)
                if src and src != n["id"]:
                    key = (src, n["id"])
                    if key not in seen_edges:
                        seen_edges.add(key)
                        edges.append({"kind": "prereq", "src": src, "dst": n["id"]})
    # 反向 uses（去重）
    uses = collections.defaultdict(list)
    for e in edges:
        if e["kind"] == "prereq":
            uses[e["src"]].append(e["dst"])
    for n in nodes.values():
        n["prereqs"] = sorted({e["src"] for e in edges
                               if e["kind"] == "prereq" and e["dst"] == n["id"]})
        n["used_by"] = sorted(set(uses.get(n["id"], [])))

    counts = collections.Counter(n["role"] for n in nodes.values())
    assigned = collections.Counter(k for n in nodes.values() for k in n.get("decl_keys", []))
    return {
        "pack": pack,
        "node_count": len(nodes),
        "role_counts": dict(counts),
        "decl_total": len(decl_doc["decls"]) if decl_doc else 0,
        "decl_assigned": sum(1 for v in assigned.values() if v),
        "nodes": nodes,
        "edges": edges,
    }


def save(pack: str) -> Path:
    d = build(pack)
    p = config.pack_dir(pack) / "segments.json"
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def load(pack: str) -> dict | None:
    p = config.pack_dir(pack) / "segments.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def validate_units(pack: str, d: dict) -> list[str]:
    ids = set((d.get("nodes") or {}).keys())
    errs = []
    units = config.pack_dir(pack) / "units"
    for p in sorted(units.glob("*.json")):
        u = json.loads(p.read_text(encoding="utf-8"))
        for sid in u.get("segment_ids") or []:
            if sid not in ids:
                errs.append(f"{p.stem}: segment_ids 不在图里 {sid}")
    return errs


def validate(d: dict) -> list[str]:
    errs = []
    nodes = d.get("nodes") or {}
    ids = set(nodes)
    seen_decl: dict[str, str] = {}
    for n in nodes.values():
        for k in n.get("decl_keys", []):
            if k in seen_decl:
                errs.append(f"声明 {k} 同时属于 {seen_decl[k]} 和 {n['id']}")
            seen_decl[k] = n["id"]
    for n in nodes.values():
        for e in n.get("prereqs", []):
            if e not in ids:
                errs.append(f"{n['id']}: prereq 节点不存在 {e}")
            elif e == n["id"]:
                errs.append(f"{n['id']}: prereq 指向自己")
        for e in n.get("used_by", []):
            if e not in ids:
                errs.append(f"{n['id']}: used_by 节点不存在 {e}")
    # next 链必须同一 module 内连续
    for e in d.get("edges", []):
        if e.get("kind") == "next" and (e["src"] not in ids or e["dst"] not in ids):
            errs.append(f"next 边引用不存在节点 {e}")
    return errs
