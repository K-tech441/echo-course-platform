"""Module DAG：module 是 area 下的偏序单位，不是平面列表。

节点 = module；边 = 在选中集合内的 import 先修。
输出 `modules.json`：edges / transitive / topo_order / cycles。
"""

from __future__ import annotations

import json
from pathlib import Path

from . import branch_spec, config, course as course_mod, imports


def _selected_modules(pack: str) -> list[str]:
    """course 是主输入；branch 只作兼容 fallback。"""
    c = course_mod.load(pack)
    mods = list((c.get("area") or {}).get("modules") or [])
    if not mods:
        mods = list(branch_spec.load(pack).get("modules") or [])
    return list(dict.fromkeys(mods))

SCHEMA = "module-graph-v1"


def path(pack: str) -> Path:
    return config.pack_dir(pack) / "modules.json"


def build(pack: str) -> dict:
    mods = _selected_modules(pack)
    mods = list(dict.fromkeys(mods))
    direct = imports.dag(mods, transitive=False)
    trans = imports.dag(mods, transitive=True)
    # 教学先修用传递依赖（中间模块未选中时也能连上）；直接 import 只作展示。
    rank = {m: -len(trans.get(m, [])) for m in mods}
    order, rest = imports.topo(mods, trans, rank)
    return {
        "schema_version": SCHEMA,
        "pack": pack,
        "modules": mods,
        "edges": {m: direct.get(m, []) for m in mods},
        "transitive": {m: trans.get(m, []) for m in mods},
        "order": order,
        "cycles": rest,
        "declared_order": mods,
    }


def save(pack: str, d: dict) -> Path:
    p = path(pack)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def load(pack: str) -> dict | None:
    p = path(pack)
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def validate(d: dict) -> list[str]:
    errs: list[str] = []
    mods = set(d.get("modules") or [])
    if not mods:
        errs.append("modules 为空")
    for m, deps in (d.get("edges") or {}).items():
        if m not in mods:
            errs.append(f"edge 源不在 modules：{m}")
        for x in deps:
            if x not in mods:
                errs.append(f"{m} 依赖未选模块：{x}")
    order = d.get("order") or []
    if set(order) != mods:
        errs.append("topo order 未覆盖全部 modules")
    if d.get("cycles"):
        errs.append(f"存在环：{d['cycles'][:5]}")
    return errs
