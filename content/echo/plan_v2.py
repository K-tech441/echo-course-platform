"""v2 计划：module DAG（外层） + concept DAG（教学层） + concept 内 atom 序。

与 v1 的区别：
- v1 把 atom 线性化，bundle 只是 module；
- v2 先排 concept，再在 concept 内排 atom；
- 同一个 concept 的 block/atom 不再被拆成两讲。
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from . import build, config, concepts as concepts_mod, imports, plan as plan_mod


def _kahn(nodes, deps, priority):
    """deps[n] = 依赖集合（n 依赖 deps[n]）。返回 (order, leftover)。"""
    import heapq
    indeg = {n: len(deps.get(n, set())) for n in nodes}
    children = defaultdict(list)
    for n, ds in deps.items():
        for d in ds:
            children[d].append(n)
    heap = [(priority(n), n) for n in nodes if indeg[n] == 0]
    heapq.heapify(heap)
    out, done = [], set()
    while heap:
        _, n = heapq.heappop(heap)
        if n in done:
            continue
        done.add(n); out.append(n)
        for c in children[n]:
            indeg[c] -= 1
            if indeg[c] == 0:
                heapq.heappush(heap, (priority(c), c))
    return out, [n for n in nodes if n not in done]


def build_plan_v2(pack: str, concepts_doc: dict | None = None) -> dict:
    cd = concepts_doc or concepts_mod.build_concepts(pack)
    concepts = {c["id"]: c for c in cd["concepts"]}
    modules = sorted({c["module"] for c in cd["concepts"]})
    mdag = imports.dag(modules, transitive=True)
    morder, mrest = imports.topo(modules, mdag, imports.module_ranks(
        [a for c in cd["concepts"] for a in [{"module": c["module"], "rank": 0}]]))
    mrank = {m: i for i, m in enumerate(morder + mrest)}

    deps: dict[str, set[str]] = {c: set() for c in concepts}
    for e in cd.get("edges", []):
        if e["src"] in deps and e["dst"] in deps:
            deps[e["src"]].add(e["dst"])
    prio = lambda cid: (mrank.get(concepts[cid]["module"], 10**9), concepts[cid]["label"], cid)
    order, rest = _kahn(list(concepts), deps, prio)
    order += sorted(rest, key=prio)

    # concept 内 atom 序：沿用 v1 plan 的 atom 顺序
    p1 = plan_mod.load_plan(pack) or plan_mod.build_plan(pack)
    atom_pos = {a: i for i, a in enumerate(p1.get("order", []))}
    concept_seq = []
    atom_order = []
    for cid in order:
        c = concepts[cid]
        atoms = sorted(c["atoms"], key=lambda a: (atom_pos.get(a, 10**9), a))
        atom_order += atoms
        concept_seq.append({
            "id": cid, "module": c["module"], "label": c["label"],
            "source_title": c.get("source_title", ""),
            "atoms": atoms,
            "blocks": c.get("blocks", []),
        })

    violations = [
        {"src": e["src"], "dst": e["dst"], "layers": e["layers"]}
        for e in cd.get("edges", [])
        if e["src"] in {x["id"] for x in concept_seq} and e["dst"] in {x["id"] for x in concept_seq}
        and [x["id"] for x in concept_seq].index(e["dst"]) > [x["id"] for x in concept_seq].index(e["src"])
    ]
    return {
        "pack": pack,
        "mode": "concept",
        "generated_at": plan_mod._now(),
        "order": [c["id"] for c in concept_seq],
        "atom_order": atom_order,
        "concepts": concept_seq,
        "violations": violations,
        "stats": {
            "concepts": len(concept_seq),
            "atoms": len(atom_order),
            "modules": len(modules),
            "concept_edges": len(cd.get("edges", [])),
            "violations": len(violations),
            "unmapped_atoms": cd.get("stats", {}).get("unmapped_atoms", 0),
        },
    }


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.plan_v2")
    ap.add_argument("--pack", default="measure-area")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    data = build_plan_v2(args.pack)
    text = json.dumps(data, ensure_ascii=False, indent=1)
    if args.out:
        p = Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text + "\n", encoding="utf-8")
        print(f"written: {p}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
