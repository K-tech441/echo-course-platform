"""branch v2：module selection spec。

branch 的唯一核心是 `select.modules`（module 是 import 单位）。
targets/depth/known/frontier 不再是选择依据：
- targets 可作 coverage 兼容，由 module 内声明派生；
- known/frontier 只影响 base/coverage，不影响 module 集合。
"""

from __future__ import annotations

import json

from . import build, config, imports


def _legacy_modules(pack: str, b: dict) -> list[str]:
    """旧 branch 兼容：用 base 规则反推 content modules（只用于迁移）。"""
    atoms = build.load_atoms(pack)["atoms"]
    goal = b.get("goal") or {}
    prefixes = list(b.get("base_modules", [])) + ["Mathlib.Tactic"]
    targets = set(goal.get("targets", []))
    area = b.get("area") or (b.get("scope") or {}).get("area")
    known = set((b.get("learner") or {}).get("known", []))
    frontier = {e.get("atom") for e in (b.get("frontier") or []) if e.get("atom")}
    drop = known | frontier
    base = {
        a["fqn"] for a in atoms
        if a["fqn"] not in targets and a["fqn"] not in drop
        and (a.get("is_instance", False)
             or (prefixes and any(a["module"].startswith(p) for p in prefixes))
             or (area and not a["module"].startswith(f"Mathlib.{area}")))
    }
    return sorted({a["module"] for a in atoms if a["fqn"] not in base})


def load(pack: str) -> dict:
    p = config.pack_dir(pack) / "branch.json"
    if not p.exists():
        return {"pack": pack, "modules": [], "legacy": True, "targets": [],
                "known": [], "frontier": [], "source": {}, "meta": {}}
    b = json.loads(p.read_text(encoding="utf-8"))
    sel = b.get("select") or {}
    modules = list(sel.get("modules") or [])
    candidate_prefixes = list(sel.get("candidate_prefixes") or sel.get("prefixes") or [])
    if not modules and candidate_prefixes:
        mods = []
        for pref in candidate_prefixes:
            mods.extend(imports.modules_under_prefix(pref))
        if not mods:
            atoms = build.load_atoms(pack)
            mods = [a["module"] for a in atoms["atoms"]
                    if any(a["module"] == p or a["module"].startswith(p + ".") for p in candidate_prefixes)]
        modules = sorted(set(mods))
    if not modules and "select" not in b:
        modules = _legacy_modules(pack, b)
    exclude = set(sel.get("exclude") or [])
    modules = [m for m in dict.fromkeys(modules) if m not in exclude]
    goal = b.get("goal") or {}
    learner = b.get("learner") or {}
    meta = b.get("meta") or {}
    return {
        "pack": pack,
        "modules": modules,
        "source": b.get("source") or goal.get("source") or {},
        "meta": meta,
        "candidate_prefixes": candidate_prefixes,
        "legacy": "select" not in b,
        "targets": goal.get("targets") or meta.get("targets") or [],
        "known": learner.get("known") or meta.get("known") or [],
        "frontier": [e.get("atom") for e in (b.get("frontier") or meta.get("frontier") or [])
                     if e.get("atom")],
        "base_freeze": (b.get("base") or {}).get("freeze") or [],
    }


def targets(pack: str) -> list[str]:
    d = load(pack)
    if d["targets"]:
        return d["targets"]
    if not d["modules"]:
        return []
    # 延迟导入，避免 goal <-> branch_spec 循环
    from . import goal
    return goal.module_targets(d["modules"])[0]


def save(pack: str, data: dict) -> None:
    p = config.pack_dir(pack) / "branch.json"
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
