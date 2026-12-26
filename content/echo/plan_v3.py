"""v3 计划：module import DAG（外层）+ 源码顺序（主序）。

依赖图只用于校验：如果先修课出现在源码后面，报 violation；
默认不自动重排。只有 `--repair` 才做拓扑修复。
lesson 由 lessons.py 产生；concept 不参与。
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from . import build, imports, lessons as lessons_mod, plan as plan_mod


def _kahn(nodes, deps, priority):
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


def build_plan_v3(pack: str, lessons_doc: dict | None = None, repair: bool = False) -> dict:
    ld = lessons_doc or lessons_mod.build_lessons(pack)
    ls = {l["id"]: l for l in ld["lessons"]}
    atoms_doc = build.load_atoms(pack)
    modules = sorted({l["module"] for l in ld["lessons"]})
    mdag = imports.dag(modules, transitive=True)
    morder, mrest = imports.topo(modules, mdag, imports.module_ranks(
        [{"module": m, "rank": 0} for m in modules]))
    mrank = {m: i for i, m in enumerate(morder + mrest)}

    atom_lesson = {}
    for l in ld["lessons"]:
        for a in l["atoms"]:
            atom_lesson[a] = l["id"]

    deps: dict[str, set[str]] = {lid: set() for lid in ls}
    for e in atoms_doc["edges"]:
        a, b = atom_lesson.get(e["src"]), atom_lesson.get(e["dst"])
        if a and b and a != b:
            deps[a].add(b)

    def prio(lid):
        l = ls[lid]
        return (mrank.get(l["module"], 10**9), l.get("start") or 0, l["title"], lid)

    # 作者源码顺序（模块 import 序 + 模块内 start）是主序，不做自动拓扑重排。
    source_order = sorted(ls, key=prio)
    pos = {lid: i for i, lid in enumerate(source_order)}
    violations = [
        {"src": a, "dst": b, "src_pos": pos[a], "dst_pos": pos[b]}
        for a, bs in deps.items() for b in bs
        if pos[b] > pos[a]
    ]
    _, rest = _kahn(list(ls), deps, prio)
    order = source_order
    if repair:
        order = _kahn(list(ls), deps, prio)[0] + sorted(rest, key=prio)
    seq = [{**ls[lid], "atoms": ls[lid]["atoms"]} for lid in order]
    return {
        "pack": pack, "mode": "source-order-repaired" if repair else "source-order",
        "generated_at": plan_mod._now(),
        "order": order,
        "lessons": seq,
        "violations": violations,
        "stats": {
            "modules": len(modules),
            "lessons": len(ls),
            "atoms": len(atom_lesson),
            "lesson_edges": sum(len(v) for v in deps.values()),
            "violations": len(violations),
            "cycles": len(rest),
        },
    }


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.plan_v3")
    ap.add_argument("--pack", default="measure-area")
    ap.add_argument("--out", default=None)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--repair", action="store_true", help="允许依赖拓扑修复；默认保留源码主序")
    args = ap.parse_args(argv)
    d = build_plan_v3(args.pack, repair=args.repair)
    if args.out:
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"written: {p}")
    s = d["stats"]
    print(f"mode={d['mode']} modules={s['modules']} lessons={s['lessons']} atoms={s['atoms']} "
          f"lesson_edges={s['lesson_edges']} violations={s['violations']} cycles={s['cycles']}")
    for l in d["lessons"][: args.limit]:
        print(f"  {l['module'].split('.')[-1]} :: {l['title']} · atoms={len(l['atoms'])}")
    return 0 if s["violations"] == 0 and s["cycles"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
