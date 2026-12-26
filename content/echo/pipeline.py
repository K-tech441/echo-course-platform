"""管线总入口：把 branch/atoms/lessons/plan-v3/units/gate 串成一个状态视图。

设计原则：
- v3 是主路径：module import DAG + 作者源码顺序；
- v1/v2 保留为 legacy/audit，不在默认 refresh 里生成；
- 每个阶段只报告“产物是否存在、是否新鲜、是否一致”，不隐式改讲义。
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from . import branch_check, build, checks, config, decl_index as decl_index_mod, lessons as lessons_mod, module_graph as module_graph_mod, module_lecture as module_lecture_mod, plan_v3 as plan_v3_mod, segment_graph as segment_graph_mod, unit_order as unit_order_mod


def _mtime(p: Path) -> float:
    return p.stat().st_mtime if p.exists() else 0.0


def _age(p: Path) -> str:
    if not p.exists():
        return "missing"
    sec = max(0, int(time.time() - _mtime(p)))
    if sec < 60:
        return f"{sec}s"
    if sec < 3600:
        return f"{sec // 60}m"
    return f"{sec // 3600}h"


def status(pack: str, with_gate: bool = False) -> dict:
    base = config.pack_dir(pack)
    branch = base / "branch.json"
    atoms = base / "atoms.json"
    concepts = base / "concepts.json"
    plan2 = base / "plan_v2.json"
    lessons_file = base / "lessons.json"
    plan3 = base / "plan_v3.json"
    units = sorted((base / "units").glob("*.json"))

    stages = []
    stages.append({"stage": "branch", "path": str(branch), "state": "ok" if branch.exists() else "missing",
                   "age": _age(branch)})
    course_file = base / "course.json"
    stages.append({"stage": "course", "path": str(course_file),
                   "state": "ok" if course_file.exists() else "missing", "age": _age(course_file)})
    modules_file = base / "modules.json"
    stages.append({"stage": "module-graph", "path": str(modules_file),
                   "state": "ok" if modules_file.exists() else "missing", "age": _age(modules_file)})
    stages.append({"stage": "module-lectures", "path": str(module_lecture_mod.root(pack)),
                   "state": "ok" if module_lecture_mod.status(pack)["modules"] else "missing",
                   "age": _age(module_lecture_mod.root(pack))})
    stages.append({"stage": "atoms", "path": str(atoms), "state": "ok" if atoms.exists() else "missing",
                   "age": _age(atoms)})
    decls_file = base / "decls.json"
    stages.append({"stage": "decls", "path": str(decls_file),
                   "state": "ok" if decls_file.exists() else "missing",
                   "age": _age(decls_file)})
    stages.append({"stage": "legacy.concepts", "path": str(concepts),
                   "state": "legacy" if concepts.exists() else "missing", "age": _age(concepts)})
    stages.append({"stage": "legacy.plan-v2", "path": str(plan2),
                   "state": "legacy" if plan2.exists() else "missing", "age": _age(plan2)})
    stages.append({"stage": "lessons", "path": str(lessons_file),
                   "state": ("missing" if not lessons_file.exists() else
                             "stale" if _mtime(lessons_file) < max(_mtime(branch), _mtime(atoms)) else "ok"),
                   "age": _age(lessons_file)})
    stages.append({"stage": "plan-v3", "path": str(plan3),
                   "state": ("missing" if not plan3.exists() else
                             "stale" if _mtime(plan3) < max(_mtime(lessons_file), _mtime(atoms)) else "ok"),
                   "age": _age(plan3)})
    seg = base / "segments.json"
    stages.append({"stage": "segment-graph", "path": str(seg),
                   "state": ("missing" if not seg.exists() else
                             "stale" if _mtime(seg) < max(_mtime(lessons_file), _mtime(atoms)) else "ok"),
                   "age": _age(seg)})

    ld = None
    try:
        ld = lessons_mod.build_lessons(pack)
    except Exception as e:  # noqa: BLE001
        stages.append({"stage": "lessons.build", "state": "error", "detail": str(e)})
    plan = None
    try:
        plan = plan_v3_mod.build_plan_v3(pack)
    except Exception as e:  # noqa: BLE001
        stages.append({"stage": "plan-v3.build", "state": "error", "detail": str(e)})
    uo = unit_order_mod.build_unit_order(pack)
    bc = branch_check.check(pack)
    sg = segment_graph_mod.load(pack)

    result = {
        "pack": pack, "stages": stages,
        "lessons": ld["stats"] if ld else None,
        "plan_v3": plan["stats"] if plan else None,
        "decls": ({"decl_count": (decl_index_mod.load(pack) or {}).get("decl_count"),
                   "ref_count": (decl_index_mod.load(pack) or {}).get("ref_count")}
                  if decls_file.exists() else None),
        "segment_graph": ({"nodes": sg["node_count"], "roles": sg["role_counts"]} if sg else None),
        "units": uo["stats"], "unit_errors": uo["errors"],
        "unit_order_violations": uo["order_violations"],
        "unit_annotated": sum(1 for u in units if json.loads(u.read_text(encoding="utf-8")).get("lesson_ids")),
        "branch_check": bc,
    }
    if with_gate:
        g = checks.check_pack(pack, strict=True)
        result["gate"] = {"ok": g["gate"], "strict": g.get("strict", True)}
    return result


def refresh(pack: str) -> dict:
    base = config.pack_dir(pack)
    base.mkdir(parents=True, exist_ok=True)
    dd = decl_index_mod.build(pack)
    (base / "decls.json").write_text(json.dumps(dd, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    mg = module_graph_mod.build(pack)
    (base / "modules.json").write_text(json.dumps(mg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ld = lessons_mod.build_lessons(pack)
    (base / "lessons.json").write_text(json.dumps(ld, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    plan = plan_v3_mod.build_plan_v3(pack, lessons_doc=ld)
    (base / "plan_v3.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    sg_path = segment_graph_mod.save(pack)
    sg = json.loads(sg_path.read_text(encoding="utf-8"))
    uo = unit_order_mod.build_unit_order(pack, annotate=True)
    return {"lessons": ld["stats"], "plan_v3": plan["stats"],
            "decls": {k: dd[k] for k in ("decl_count", "generated_count", "ref_count")},
            "module_graph": {"modules": len(mg["modules"]), "edges": sum(len(v) for v in mg["edges"].values()),
                             "cycles": mg["cycles"]},
            "segment_graph": {"nodes": sg["node_count"], "roles": sg["role_counts"]},
            "unit_order": uo}


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.pipeline")
    ap.add_argument("--pack", default="measure-area")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--gate", action="store_true")
    args = ap.parse_args(argv)
    if args.refresh:
        r = refresh(args.pack)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    r = status(args.pack, with_gate=args.gate)
    for s in r["stages"]:
        print(f"{s['stage']:18} {s.get('state'):9} {s.get('age',''):8} {s.get('path','')}")
    print(f"lessons={r['lessons']}")
    print(f"decls={r.get('decls')}")
    print(f"plan-v3={r['plan_v3']}")
    print(f"segment-graph={r.get('segment_graph')}")
    print(f"units={r['units']} unit_errors={len(r['unit_errors'])} "
          f"order_violations={r['unit_order_violations']} annotated={r['unit_annotated']}")
    bc = r.get("branch_check") or {}
    print(f"branch_errors={len(bc.get('errors', []))} branch_warnings={len(bc.get('warnings', []))}")
    for w in bc.get("warnings", [])[:8]:
        print("  BRANCH WARN", w)
    if "gate" in r:
        print(f"gate={r['gate']}")
    ok = (not bc.get("errors") and not r["unit_errors"] and not r["unit_order_violations"]
          and (r.get("gate", {}).get("ok", True)))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
