"""draft → unit 的正式升格通道。

只做机械工作：移动文件、补 v3 元数据（modules/lesson_ids/covered_blocks/plan_order/source_range）、
去掉 legacy `concept`。不写散文、不跑 gate。
"""

from __future__ import annotations

import json

from . import config, plan_v3, unit_order


def _clean(name, i):
    if not name or "_hyg" in name or "._@" in name or name.startswith("inst."):
        return f"arg{i}"
    return name


def promote(pack: str, unit: str, force: bool = False) -> dict:
    base = config.pack_dir(pack)
    src = base / "drafts" / f"{unit}.json"
    dst = base / "units" / f"{unit}.json"
    if not src.exists():
        return {"ok": False, "error": f"draft not found: {src}"}
    if dst.exists() and not force:
        return {"ok": False, "error": f"unit already exists: {dst}"}
    u = json.loads(src.read_text(encoding="utf-8"))
    for i, h in enumerate(u.get("sections", {}).get("hypotheses", [])):
        h["name"] = _clean(h.get("name"), i)
    for i, h in enumerate((u.get("spec") or {}).get("hypotheses", [])):
        h["binder"] = _clean(h.get("binder"), i)
    u.pop("concept", None)
    u.pop("todo", None)
    u["schema_version"] = "v3"
    u["status"] = "promoted"
    dst.write_text(json.dumps(u, ensure_ascii=False, indent=1), encoding="utf-8")
    src.unlink()
    # 用同一份 plan-v3 补 lesson/block 元数据
    uo = unit_order.build_unit_order(pack, annotate=True)
    return {"ok": True, "unit": unit, "dst": str(dst),
            "errors": uo["errors"], "order_violations": uo["order_violations"]}


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.promote")
    ap.add_argument("--pack", default="measure-area")
    ap.add_argument("--unit", required=True)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    r = promote(args.pack, args.unit, force=args.force)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
