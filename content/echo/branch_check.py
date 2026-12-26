"""branch.json 的 schema/一致性检查。

v2 的核心只有 `select.modules`（module selection）。其余字段只应在 `meta`。
"""

from __future__ import annotations

import json

from . import config, imports


def check(pack: str) -> dict:
    p = config.pack_dir(pack) / "branch.json"
    errors: list[str] = []
    warnings: list[str] = []
    if not p.exists():
        return {"ok": False, "errors": ["missing branch.json"], "warnings": []}
    b = json.loads(p.read_text(encoding="utf-8"))
    sel = b.get("select") or {}
    modules = list(sel.get("modules") or [])
    candidate_prefixes = list(sel.get("candidate_prefixes") or sel.get("prefixes") or [])
    exclude = set(sel.get("exclude") or [])
    if not modules and not candidate_prefixes:
        errors.append("select.modules and select.candidate_prefixes are both empty")
    if len(set(modules)) != len(modules):
        warnings.append("select.modules contains duplicates")
    # 候选 module 数（只做提示，不参与选择）
    cand_count = 0
    for pref in candidate_prefixes:
        d = config.MATHLIB / pref.replace(".", "/")
        if d.is_dir():
            cand_count += sum(1 for _ in d.rglob("*.lean"))
    if modules and candidate_prefixes and cand_count and cand_count != len(modules):
        warnings.append("candidate_prefixes is ignored because select.modules is non-empty")
    if candidate_prefixes and modules and cand_count and cand_count > len(modules):
        warnings.append(f"candidate_prefixes has {cand_count} modules but select.modules selects {len(modules)}; "
                        "area is provenance, not full selection")
    missing = [m for m in modules if imports.module_file(m) is None]
    if missing:
        errors.append(f"select.modules not found: {missing[:8]}")
    miss_ex = []
    for m in exclude:
        if imports.module_file(m) is None and not (config.MATHLIB / m.replace(".", "/")).is_dir():
            miss_ex.append(m)
    if miss_ex:
        errors.append(f"select.exclude not found: {miss_ex[:8]}")
    # v1 字段若还在，明确标 legacy
    legacy = [k for k in ("goal", "base_modules", "area", "learner", "scope", "mode",
                          "spine", "reference", "status", "frontier") if k in b]
    if legacy:
        warnings.append(f"legacy top-level fields still present: {legacy}; move to meta/select")
    if "select" not in b:
        errors.append("branch has no select (v1 schema); migrate to branch v2")
    # 检查 base freeze 的 module 存在性
    freeze = (b.get("base") or {}).get("freeze") or []
    def exists_module(m: str) -> bool:
        if imports.module_file(m) is not None:
            return True
        d = config.MATHLIB / m.replace(".", "/")
        return d.is_dir()
    miss_base = [m for m in freeze if not exists_module(m)]
    if miss_base:
        errors.append(f"base.freeze modules not found: {miss_base[:8]}")
    # meta 的展示字段
    meta = b.get("meta") or {}
    for key in ("targets", "depth", "known", "spine", "reference"):
        if key in meta:
            warnings.append(f"meta.{key} is display/coverage-only; it does not select modules")
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "stats": {"modules": len(modules), "candidate_prefixes": len(candidate_prefixes),
                      "candidate_modules": cand_count,
                      "exclude": len(exclude), "freeze": len(freeze),
                      "meta_keys": sorted(meta)}}


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.branch-check")
    ap.add_argument("--pack", default="measure-area")
    args = ap.parse_args(argv)
    r = check(args.pack)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
