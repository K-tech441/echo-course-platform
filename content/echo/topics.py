"""主题映射：原子 → mathlib 策展主题（docs/overview.yaml 的 area/group）。

规则（从强到弱）：
1. 原子名本身是 overview 里的概念声明；
2. 命名主概念（首段，大小写不敏感）命中 overview 的概念声明；
3. 沿依赖边 BFS，取**同一领域**里最近的概念声明；
4. 都没有 ⟹ 返回 None（调用方回退到目录章）。

领域由模块前缀给出（Topology → Topology，Data → Data structures …），
避免把拓扑原子误挂到 `Data structures / Sets`。
"""

from __future__ import annotations

import collections
import json

from . import config, docs

AREA_BY_PREFIX = {
    "Mathlib.Topology": "Topology",
    "Mathlib.Analysis": "Analysis",
    "Mathlib.MeasureTheory": "Analysis",
    "Mathlib.Probability": "Probability Theory",
    "Mathlib.Algebra": "General algebra",
    "Mathlib.RingTheory": "General algebra",
    "Mathlib.GroupTheory": "General algebra",
    "Mathlib.FieldTheory": "General algebra",
    "Mathlib.LinearAlgebra": "Linear algebra",
    "Mathlib.Data": "Data structures",
    "Mathlib.Order": "Data structures",
    "Mathlib.Logic": "Logic and computation",
    "Mathlib.SetTheory": "Logic and computation",
    "Mathlib.Computability": "Logic and computation",
    "Mathlib.Geometry": "Geometry",
    "Mathlib.Combinatorics": "Combinatorics",
    "Mathlib.Dynamics": "Dynamics",
    "Mathlib.CategoryTheory": "General algebra",
    "Mathlib.NumberTheory": "General algebra",
}


def area_of_module(module: str) -> str | None:
    for prefix, area in AREA_BY_PREFIX.items():
        if module == prefix or module.startswith(prefix + "."):
            return area
    return None


def concept_map() -> dict[str, dict]:
    idx = docs.load_docs_index().get("overview", [])
    return {e["decl"]: e for e in idx if e.get("decl")}


def _head(fqn: str) -> str:
    return fqn.split(".")[0] if "." in fqn else fqn.split("_")[0]


def assign(atoms: list[dict], edges: list[dict]) -> dict[str, dict]:
    cmap = concept_map()
    by_lower = {k.lower(): v for k, v in cmap.items()}
    adj: dict[str, list[str]] = collections.defaultdict(list)
    for e in edges:
        adj[e["src"]].append(e["dst"])

    out: dict[str, dict] = {}
    for a in atoms:
        fqn = a["fqn"]
        area = area_of_module(a["module"])
        hit = cmap.get(fqn) or by_lower.get(_head(fqn).lower())
        if hit is None:
            dist = {fqn: 0}
            q = collections.deque([fqn])
            while q:
                x = q.popleft()
                e = cmap.get(x)
                if e and (area is None or e.get("area") == area):
                    hit = e
                    break
                for y in adj.get(x, []):
                    if y not in dist:
                        dist[y] = dist[x] + 1
                        q.append(y)
        if hit:
            out[fqn] = {"area": hit.get("area"), "group": hit.get("group"),
                        "concept": hit.get("concept"), "source": "overview"}
        else:
            out[fqn] = {"area": None, "group": None, "concept": None, "source": "fallback"}
    return out
