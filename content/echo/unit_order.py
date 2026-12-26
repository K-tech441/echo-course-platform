"""把 units 映射到 plan-v3 的 source-order lesson 序列。

只写元数据/报告，不改讲义内容：
- unit.lesson_ids：covered_atoms 命中的 v3 lesson；
- unit.plan_order：最早 lesson 在 source-order 中的位置；
- 检查 atom 覆盖、重复、unit 顺序是否与 plan-v3 一致。
"""

from __future__ import annotations

import json
from pathlib import Path

from . import config, plan_v3


def build_unit_order(pack: str, annotate: bool = False) -> dict:
    plan = plan_v3.build_plan_v3(pack)
    lessons = plan["lessons"]
    atom_lesson = {}
    for i, l in enumerate(lessons):
        for a in l["atoms"]:
            atom_lesson[a] = (i, l["id"], l["module"])
    base = config.pack_dir(pack)
    units = []
    errors: list[str] = []
    seen: dict[str, str] = {}
    for p in sorted((base / "units").glob("*.json")):
        u = json.loads(p.read_text(encoding="utf-8"))
        atoms = u.get("covered_atoms") or ([u["atom"]] if u.get("atom") else [])
        hits = []
        for a in atoms:
            if a in seen:
                errors.append(f"{p.stem}: atom {a} already in {seen[a]}")
            seen[a] = p.stem
            if a in atom_lesson:
                hits.append(atom_lesson[a])
            else:
                errors.append(f"{p.stem}: atom {a} not in plan-v3")
        if hits:
            pos, lid, mod = min(hits)
            lids = [h[1] for h in sorted(hits)]
            blocks = []
            for l in lessons:
                if l["id"] in lids:
                    blocks.extend(b.get("block_id") for b in l.get("blocks", []) if b.get("block_id"))
            rec = {"unit": p.stem, "atom": u.get("atom"), "covered_atoms": atoms,
                   "lesson_ids": lids,
                   "covered_blocks": list(dict.fromkeys(blocks)),
                   "plan_order": pos, "modules": sorted({h[2] for h in hits})}
            sel = [l for l in lessons if l["id"] in lids]
            if sel:
                rec["source_range"] = {"start": min(l.get("start") or 0 for l in sel),
                                       "end": max(l.get("end") or 0 for l in sel)}
        else:
            rec = {"unit": p.stem, "atom": u.get("atom"), "covered_atoms": atoms,
                   "lesson_ids": [], "plan_order": None, "modules": []}
            errors.append(f"{p.stem}: no v3 lesson for covered atoms")
        units.append(rec)
        if annotate:
            u["schema_version"] = "v3"
            u["lesson_ids"] = rec["lesson_ids"]
            u["covered_blocks"] = rec.get("covered_blocks", [])
            u["modules"] = rec["modules"]
            u["plan_order"] = rec["plan_order"]
            if rec.get("source_range"):
                u["source_range"] = rec["source_range"]
            p.write_text(json.dumps(u, ensure_ascii=False, indent=1), encoding="utf-8")
    ordered = sorted(units, key=lambda x: (x["plan_order"] is None, x["plan_order"] or 0, x["unit"]))
    pos = {u["unit"]: i for i, u in enumerate(ordered)}
    order_violations = [u["unit"] for i, u in enumerate(sorted(units, key=lambda x: x["unit"])) if pos[u["unit"]] != i]
    return {
        "pack": pack, "mode": "source-order", "plan_mode": plan["mode"],
        "units": units, "ordered_units": ordered,
        "errors": errors, "order_violations": order_violations,
        "stats": {"units": len(units), "covered_atoms": len(seen),
                  "plan_lessons": len(lessons), "plan_atoms": len(atom_lesson)},
    }


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.unit-order")
    ap.add_argument("--pack", default="measure-area")
    ap.add_argument("--annotate", action="store_true")
    args = ap.parse_args(argv)
    d = build_unit_order(args.pack, args.annotate)
    print(f"pack={d['pack']} plan={d['plan_mode']} units={d['stats']['units']} "
          f"atoms={d['stats']['covered_atoms']}/{d['stats']['plan_atoms']} "
          f"errors={len(d['errors'])} order_violations={d['order_violations']}")
    for u in d["ordered_units"]:
        print(f"  {u['unit']} order={u['plan_order']} atoms={u['covered_atoms']} lessons={u['lesson_ids']}")
    for e in d["errors"]:
        print("  ERROR", e)
    return 0 if not d["errors"] and not d["order_violations"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
