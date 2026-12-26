"""模块级分层：把「同一层」定义为 import 偏序里的不可比（不是深度相同）。

- 模块 DAG 取**传递** import 闭包（A 可达 B ⟹ B 必须先学）。
- level(m) = 从源点出发的最长路径长度；边 u→v 必然 level(v) ≥ level(u)+1，
  所以同一 level 的模块两两不可比（交换顺序在数学上自由）。
- 输出每层的模块、原子数、以及层内是否存在边（应为 0）。
"""

from __future__ import annotations

import collections
import json

from . import branch_spec, build, config, imports


def layers(pack: str) -> dict:
    atoms_doc = build.load_atoms(pack)
    sel = branch_spec.load(pack)
    selected = set(sel["modules"])
    drop = set(sel["known"]) | set(sel["frontier"])
    atoms = [a for a in atoms_doc["atoms"]
             if a["module"] in selected and a["fqn"] not in drop]
    modules = sorted({a["module"] for a in atoms})
    dag = imports.dag(modules, transitive=True)

    # 拓扑 + 最长路径 level
    order, rest = imports.topo(modules, dag, imports.module_ranks(atoms))
    level: dict[str, int] = {}
    for m in order:
        deps = dag.get(m, [])
        level[m] = 0 if not deps else 1 + max(level.get(d, 0) for d in deps)
    groups: dict[int, list[str]] = collections.defaultdict(list)
    for m in modules:
        groups[level[m]].append(m)
    atom_count = collections.Counter(a["module"] for a in atoms)
    out = []
    for lv in sorted(groups):
        ms = groups[lv]
        out.append({
            "level": lv,
            "modules": ms,
            "atoms": sum(atom_count[m] for m in ms),
            "within_edges": sum(1 for m in ms for d in dag.get(m, []) if d in ms),
        })
    return {"pack": pack, "modules": len(modules), "layers": out,
            "module_cycles": len(rest)}
