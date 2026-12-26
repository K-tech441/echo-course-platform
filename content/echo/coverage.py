"""参考地图的「覆盖检查」：undergrad/overview 只当清单，不参与排序。

用法：
    echo coverage --pack lib-topology-core --from undergrad --section Topology

输出：清单里的概念有多少已被本分支的原子覆盖（decl 出现在 atoms.json），缺哪些。
它回答「这个分支有没有漏掉课程视角的重要概念」，不回答「先学哪个」。
"""

from __future__ import annotations

import json

from . import build, docs


def report(pack: str, source: str = "undergrad", section: str | None = None) -> dict:
    index = docs.load_docs_index().get(source, [])
    entries = [e for e in index if not section or section.lower() in (e.get("area") or "").lower()]
    atoms = {a["fqn"] for a in build.load_atoms(pack)["atoms"]}
    covered = [e for e in entries if e.get("decl") in atoms]
    missing = [e for e in entries if e.get("decl") not in atoms]
    return {
        "pack": pack,
        "source": source,
        "section": section,
        "entries": len(entries),
        "covered": len(covered),
        "missing": len(missing),
        "covered_list": [{"concept": e.get("concept"), "decl": e.get("decl")} for e in covered],
        "missing_list": [{"concept": e.get("concept"), "decl": e.get("decl")} for e in missing],
    }
