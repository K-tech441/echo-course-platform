"""教学序线性化：原子 DAG → 章（目录）→ 章内拓扑序。

口径（2026-12-08 依据 mathlib 自身规范修正）：
- mathlib 的模块是**文件分层**（Defs / Basic / Lemmas），不是概念单位：
  一个 `Defs/Basic.lean` 的 `## Main definitions` 常列 10–20 个概念；
  一个概念又可能跨 Defs/Basic/Lemmas 三个文件。
- 所以「束」不再取「同模块连续段」，改取 **章 = 目录**（`Mathlib.Topology.Defs`），
  章内按命名约定给概念标签（`IsCompact.*` / `isCompact_…`），只作标签、不强行切分。
- 章间按目录依赖拓扑排序；章内按原子拓扑序；优先级 = (-rank, name)。
- 边 src→dst 表示 src 依赖 dst（dst 先学）；A 与 B 都算。
"""

from __future__ import annotations

import datetime as _dt
import heapq
import json
import re
from collections import defaultdict

from . import build, config, dirs, imports, topics


def _now() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def chapter_of(module: str) -> str:
    """章 = 自适应目录前缀（文件数 ≤ 40 的最长前缀，见 dirs.chapter_of）。"""
    return dirs.chapter_of(module)


def concept_of(fqn: str) -> str:
    """概念标签 = 命名约定的主概念；首字母小写以合并 `IsCompact` / `isCompact`。"""
    if "." in fqn:
        head = fqn.split(".")[0]
    else:
        head = re.split(r"[._]", fqn)[0]
    return head[:1].lower() + head[1:]


def _kahn(nodes: list[str], deps: dict[str, set[str]], parents: dict[str, list[str]],
          priority) -> tuple[list[str], list[str]]:
    heap = [(priority(n), n) for n in nodes if not deps[n]]
    heapq.heapify(heap)
    out: list[str] = []
    done: set[str] = set()
    while heap:
        _, n = heapq.heappop(heap)
        if n in done:
            continue
        out.append(n)
        done.add(n)
        for p in parents[n]:
            deps[p].discard(n)
            if not deps[p] and p not in done:
                heapq.heappush(heap, (priority(p), p))
    rest = [n for n in nodes if n not in done]
    return out, rest


def linearize(atoms_doc: dict, base: set[str] | None = None) -> dict:
    all_atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}
    base = base or set()
    atoms = {n: a for n, a in all_atoms.items() if n not in base}
    edges_all = [e for e in atoms_doc["edges"] if e["src"] in all_atoms and e["dst"] in all_atoms]
    edges = [e for e in edges_all if e["src"] in atoms and e["dst"] in atoms]
    given = [e for e in edges_all if e["src"] in atoms and e["dst"] in base]

    counts = dirs.load_counts()
    tmap = topics.assign(list(atoms.values()), atoms_doc["edges"])
    chapter = {}
    for n, a in atoms.items():
        t = tmap.get(n) or {}
        if t.get("group"):
            chapter[n] = f"topic:{t['area']}/{t['group']}"
        else:
            chapter[n] = f"dir:{dirs.chapter_of(a['module'], counts)}"
    ch_atoms: dict[str, list[str]] = defaultdict(list)
    for n in atoms:
        ch_atoms[chapter[n]].append(n)
    ch_need: dict[str, set[str]] = {c: set() for c in ch_atoms}
    ch_parents: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        cs, cd = chapter[e["src"]], chapter[e["dst"]]
        if cs != cd:
            ch_need[cs].add(cd)
            ch_parents[cd].append(cs)
    ch_priority = lambda c: (-max(atoms[n]["rank"] for n in ch_atoms[c]), c)
    ch_order, ch_rest = _kahn(list(ch_atoms), ch_need, ch_parents, ch_priority)
    ch_order += sorted(ch_rest, key=ch_priority)
    cycles_ch = ch_rest

    # 章内：先按「主题概念」分组，再在组内拓扑序
    order: list[str] = []
    bundles: list[dict] = []
    cycles_atom: list[str] = []
    for c in ch_order:
        local = ch_atoms[c]
        ckey = {n: ((tmap.get(n) or {}).get("concept") or concept_of(n)) for n in local}
        cgroups: dict[str, list[str]] = defaultdict(list)
        for n in local:
            cgroups[ckey[n]].append(n)
        cdeps: dict[str, set[str]] = {k: set() for k in cgroups}
        cparents: dict[str, list[str]] = defaultdict(list)
        for e in edges:
            if e["src"] in ckey and e["dst"] in ckey:
                a, b = ckey[e["src"]], ckey[e["dst"]]
                if a != b:
                    cdeps[a].add(b)
                    cparents[b].append(a)
        cprio = lambda k: (-max(atoms[n]["rank"] for n in cgroups[k]), k)
        corder, crest = _kahn(list(cgroups), cdeps, cparents, cprio)
        corder += sorted(crest, key=cprio)
        for cpt in corder:
            members = cgroups[cpt]
            deps = {n: set() for n in members}
            parents: dict[str, list[str]] = defaultdict(list)
            for e in edges:
                if e["src"] in deps and e["dst"] in deps:
                    deps[e["src"]].add(e["dst"])
                    parents[e["dst"]].append(e["src"])
            lo, lrest = _kahn(members, deps, parents, lambda n: (-atoms[n]["rank"], n))
            seq = lo + sorted(lrest, key=lambda n: (-atoms[n]["rank"], n))
            order += seq
            cycles_atom += lrest
            bundles.append({
                "id": f"b{len(bundles):04d}",
                "chapter": c,
                "concept": cpt,
                "atoms": seq,
                "size": len(members),
            })

    pos = {n: i for i, n in enumerate(order)}
    violations = [
        {"src": e["src"], "dst": e["dst"], "layers": e["layers"]}
        for e in edges
        if pos[e["dst"]] > pos[e["src"]]
    ]
    concepts = {n: concept_of(n) for n in atoms}
    return {
        "pack": atoms_doc["pack"],
        "generated_at": _now(),
        "order": order,
        "base": sorted(base),
        "bundles": bundles,
        "stats": {
            "atoms": len(all_atoms),
            "content_atoms": len(atoms),
            "base_atoms": len(base),
            "bundles": len(bundles),
            "max_bundle": max((b["size"] for b in bundles), default=0),
            "chapters": len(ch_atoms),
            "concepts": len(set(concepts.values())),
            "topic_assigned": sum(1 for v in tmap.values() if v.get("source") == "overview"),
            "topic_fallback": sum(1 for v in tmap.values() if v.get("source") != "overview"),
            "modules": len({a["module"] for a in atoms.values()}),
            "edges": len(edges),
            "given_edges": len(given),
            "layer_sets": atoms_doc.get("layer_stats", {}),
            "violations": len(violations),
            "cycles": len(cycles_atom),
            "chapter_cycles": len(cycles_ch),
        },
        "violations": violations[:20],
        "cycles": cycles_atom[:20],
        "chapter_cycles": cycles_ch[:20],
    }


def linearize_imports(atoms_doc: dict, base: set[str] | None = None) -> dict:
    """模块级 import DAG 当硬层序；模块内 A/B 边排细序。"""
    all_atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}
    base = base or set()
    atoms = {n: a for n, a in all_atoms.items() if n not in base}
    edges_all = [e for e in atoms_doc["edges"] if e["src"] in all_atoms and e["dst"] in all_atoms]
    edges = [e for e in edges_all if e["src"] in atoms and e["dst"] in atoms]
    given = [e for e in edges_all if e["src"] in atoms and e["dst"] in base]

    modules = sorted({a["module"] for a in atoms.values()})
    dag = imports.dag(modules, transitive=True)
    ranks = imports.module_ranks(list(atoms.values()))
    m_order, m_rest = imports.topo(modules, dag, ranks)
    tmap = topics.assign(list(atoms.values()), atoms_doc["edges"])

    order: list[str] = []
    bundles: list[dict] = []
    cycles: list[str] = []
    for m in m_order + m_rest:
        members = [n for n, a in atoms.items() if a["module"] == m]
        # 模块内部按**概念**分组：structure 与它的投影/基础 API 属于同一概念，
        # 不能因为 atom 顺序把它们拆成两个教学单元。
        ckey = {n: ((tmap.get(n) or {}).get("concept") or concept_of(n)) for n in members}
        cgroups: dict[str, list[str]] = defaultdict(list)
        for n in members:
            cgroups[ckey[n]].append(n)
        cdeps: dict[str, set[str]] = {k: set() for k in cgroups}
        cparents: dict[str, list[str]] = defaultdict(list)
        for e in edges:
            if e["src"] in ckey and e["dst"] in ckey:
                a, b = ckey[e["src"]], ckey[e["dst"]]
                if a != b:
                    cdeps[a].add(b)
                    cparents[b].append(a)
        cprio = lambda k: (-max(atoms[n]["rank"] for n in cgroups[k]), k)
        corder, crest = _kahn(list(cgroups), cdeps, cparents, cprio)
        corder += sorted(crest, key=cprio)
        for cpt in corder:
            seq_members = cgroups[cpt]
            deps = {n: set() for n in seq_members}
            parents: dict[str, list[str]] = defaultdict(list)
            for e in edges:
                if e["src"] in deps and e["dst"] in deps:
                    deps[e["src"]].add(e["dst"])
                    parents[e["dst"]].append(e["src"])
            lo, lrest = _kahn(seq_members, deps, parents, lambda n: (-atoms[n]["rank"], n))
            seq = lo + sorted(lrest, key=lambda n: (-atoms[n]["rank"], n))
            order += seq
            cycles += lrest
            topic_counts: dict[str, int] = defaultdict(int)
            for n in seq_members:
                g = (tmap.get(n) or {}).get("group")
                if g:
                    topic_counts[g] += 1
            bundles.append({
                "id": f"b{len(bundles):04d}",
                "module": m,
                "concept": cpt,
                "topic": max(topic_counts, key=topic_counts.get) if topic_counts else None,
                "atoms": seq,
                "size": len(seq_members),
            })

    pos = {n: i for i, n in enumerate(order)}
    violations = [
        {"src": e["src"], "dst": e["dst"], "layers": e["layers"]}
        for e in edges
        if pos[e["dst"]] > pos[e["src"]]
    ]
    return {
        "pack": atoms_doc["pack"],
        "order_mode": "import",
        "generated_at": _now(),
        "order": order,
        "base": sorted(base),
        "bundles": bundles,
        "stats": {
            "atoms": len(all_atoms),
            "content_atoms": len(atoms),
            "base_atoms": len(base),
            "bundles": len(bundles),
            "max_bundle": max((b["size"] for b in bundles), default=0),
            "modules": len(modules),
            "import_edges": sum(len(v) for v in dag.values()),
            "topics": len({(tmap.get(n) or {}).get("group") for n in atoms if tmap.get(n)}),
            "edges": len(edges),
            "given_edges": len(given),
            "violations": len(violations),
            "cycles": len(cycles),
            "module_cycles": len(m_rest),
        },
        "violations": violations[:20],
        "cycles": cycles[:20],
    }


def linearize_learn(atoms_doc: dict, base: set[str] | None = None) -> dict:
    """学习序 = 声明级 A/B 拓扑序；束 = 序里同模块的连续段（对象组）；主题只作标签。

    模块级 import 只取**直接** import：传递闭包会被 tactic/analysis 的 hub 连成强连通
    （实测 `Topology.Basic` 传递可达 `Compactness.Compact`），不能当层序。
    """
    all_atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}
    base = base or set()
    atoms = {n: a for n, a in all_atoms.items() if n not in base}
    edges_all = [e for e in atoms_doc["edges"] if e["src"] in all_atoms and e["dst"] in all_atoms]
    edges = [e for e in edges_all if e["src"] in atoms and e["dst"] in atoms]
    given = [e for e in edges_all if e["src"] in atoms and e["dst"] in base]

    need: dict[str, set[str]] = {n: set() for n in atoms}
    parents: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        need[e["src"]].add(e["dst"])
        parents[e["dst"]].append(e["src"])
    order, rest = _kahn(list(atoms), need, parents, lambda n: (-atoms[n]["rank"], n))
    order += sorted(rest, key=lambda n: (-atoms[n]["rank"], n))

    tmap = topics.assign(list(atoms.values()), atoms_doc["edges"])
    # 束 = 模块（对象组）；不做连续段切分，位置只记录在序列里的第一个下标
    mod_atoms: dict[str, list[str]] = defaultdict(list)
    for n in order:
        mod_atoms[atoms[n]["module"]].append(n)
    bundles: list[dict] = []
    for m in sorted(mod_atoms, key=lambda x: order.index(mod_atoms[x][0])):
        members = mod_atoms[m]
        tc: dict[str, int] = defaultdict(int)
        for n in members:
            g = (tmap.get(n) or {}).get("group")
            if g:
                tc[g] += 1
        bundles.append({
            "id": f"b{len(bundles):04d}",
            "module": m,
            "topic": max(tc, key=tc.get) if tc else None,
            "atoms": members,
            "first_pos": order.index(members[0]),
            "size": len(members),
        })

    pos = {n: i for i, n in enumerate(order)}
    violations = [
        {"src": e["src"], "dst": e["dst"], "layers": e["layers"]}
        for e in edges
        if pos[e["dst"]] > pos[e["src"]]
    ]
    modules = sorted({a["module"] for a in atoms.values()})
    dag = imports.dag(modules, transitive=False)
    first = {}
    for i, n in enumerate(order):
        first.setdefault(atoms[n]["module"], i)
    import_violations = [
        {"module": m, "imports": d}
        for m, ds in dag.items() for d in ds
        if first.get(d, 10**9) > first.get(m, 10**9)
    ]
    return {
        "pack": atoms_doc["pack"],
        "order_mode": "learn",
        "generated_at": _now(),
        "order": order,
        "base": sorted(base),
        "bundles": bundles,
        "stats": {
            "atoms": len(all_atoms),
            "content_atoms": len(atoms),
            "base_atoms": len(base),
            "bundles": len(bundles),
            "max_bundle": max((b["size"] for b in bundles), default=0),
            "modules": len(modules),
            "import_edges": sum(len(v) for v in dag.values()),
            "import_violations": len(import_violations),
            "topics": len({(tmap.get(n) or {}).get("group") for n in atoms if tmap.get(n)}),
            "edges": len(edges),
            "given_edges": len(given),
            "violations": len(violations),
            "cycles": len(rest),
        },
        "violations": violations[:20],
        "cycles": rest[:20],
        "import_violations": import_violations[:20],
    }


def save_plan(pack: str, plan: dict) -> str:
    p = config.pack_dir(pack) / "plan.json"
    p.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    return str(p)


def load_plan(pack: str) -> dict | None:
    p = config.pack_dir(pack) / "plan.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def build_plan(pack: str, mode: str | None = None) -> dict:
    from . import branch_spec
    atoms_doc = build.load_atoms(pack)
    sel = branch_spec.load(pack)
    modules = set(sel["modules"])
    known = set(sel["known"])
    frontier_entries = sel.get("frontier") or []
    frontier = set(frontier_entries)
    drop = (known | frontier) & {a["fqn"] for a in atoms_doc["atoms"]}
    if drop:
        atoms_doc = {
            **atoms_doc,
            "atoms": [a for a in atoms_doc["atoms"] if a["fqn"] not in drop],
            "edges": [e for e in atoms_doc["edges"]
                      if e["src"] not in drop and e["dst"] not in drop],
        }
    base = {a["fqn"] for a in atoms_doc["atoms"]
            if a["module"] not in modules
            or any(a["module"] == f or a["module"].startswith(f + ".") for f in (sel.get("base_freeze") or []))}
    mode = mode or (sel.get("meta") or {}).get("order_mode", "import")
    if mode == "learn":
        plan = linearize_learn(atoms_doc, base)
    elif mode == "import":
        plan = linearize_imports(atoms_doc, base)
    else:
        plan = linearize(atoms_doc, base)
    plan["known"] = sorted(known & drop)
    plan["frontier"] = [{"atom": a} for a in frontier_entries if a in drop]
    plan["stats"]["known_atoms"] = len(known & drop)
    plan["stats"]["frontier_atoms"] = len(frontier & drop)
    plan["path"] = save_plan(pack, plan)
    return plan
