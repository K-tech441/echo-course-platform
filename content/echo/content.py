"""从 branch + atoms 直接算 content atoms（v3 主路径）。

不依赖 v1 plan/order，也不依赖 units：
- targets / known / frontier 不丢；
- base_modules + Mathlib.Tactic 前缀、instances、area 外模块视为 base；
- 其余为 content。
"""

from __future__ import annotations

import json

from . import branch_spec, build


def content_atoms(pack: str) -> set[str]:
    atoms_doc = build.load_atoms(pack)
    sel = branch_spec.load(pack)
    modules = set(sel["modules"])
    freeze = list(sel.get("base_freeze") or [])
    drop = set(sel["known"]) | set(sel["frontier"])

    def is_frozen(m: str) -> bool:
        return any(m == f or m.startswith(f + ".") for f in freeze)

    return {a["fqn"] for a in atoms_doc["atoms"]
            if a["module"] in modules and a["fqn"] not in drop and not is_frozen(a["module"])}
