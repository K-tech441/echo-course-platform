"""只读的 atom 顺序来源：plan_v3 优先，其次 plan.json，否则空。

禁止在这里 build_plan()，避免读路径写盘。
"""

from __future__ import annotations

import json

from . import config


def atom_order(pack: str) -> list[str]:
    p3 = config.pack_dir(pack) / "plan_v3.json"
    if p3.exists():
        d = json.loads(p3.read_text(encoding="utf-8"))
        order = [a for l in d.get("lessons", []) for a in l.get("atoms", [])]
        if order:
            return order
    p1 = config.pack_dir(pack) / "plan.json"
    if p1.exists():
        return list(json.loads(p1.read_text(encoding="utf-8")).get("order", []))
    return []
