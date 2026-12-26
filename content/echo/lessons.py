"""v3：module-first 的 lesson 模型。

module = 语义锚点 / 父级
lesson = module 内一个非空 `/-! ###` 分节；没有分节时整个 module 是一个 lesson
block  = command block（source.py）
atom   = declaration（只做索引/依赖）

concept 不参与这里的切分。
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from . import build, concepts as concepts_mod, config, content as content_mod, source


ANCHOR = {"class", "structure", "inductive", "def", "abbrev", "irreducible_def", "axiom"}
MAJOR = {"class", "structure", "inductive"}
API_KINDS = {"theorem", "lemma", "instance", "alias", "attribute", "export"}


def _cluster_container(module_title: str, section: str | None, blocks: list[dict]) -> list[dict]:
    """一个 sectioning-comment 容器内，按 primary anchor 切 definition+API 簇。

    primary anchor = class/structure/inductive/def/abbrev/...
    API（theorem/lemma/instance/alias/attribute...）归到最近的前一个 anchor。
    """
    bs = sorted(blocks, key=lambda b: b.get("start") or 0)
    anchors = [b for b in bs if b.get("kind") in ANCHOR]
    if not anchors:
        return [{
            "title": section or module_title,
            "section": section,
            "blocks": bs,
            "primary": None,
        }]
    out = []
    prefix: list[dict] = []
    cur: dict | None = None
    for b in bs:
        if b.get("kind") in ANCHOR:
            if cur is not None:
                out.append(cur)
            title = b.get("qualname") or b.get("name") or section or module_title
            cur = {"title": title, "section": section,
                   "blocks": prefix + [b], "primary": title}
            prefix = []
        elif cur is not None:
            cur["blocks"].append(b)
        else:
            prefix.append(b)
    if cur is not None:
        out.append(cur)
    elif prefix:
        out.append({"title": section or module_title, "section": section,
                    "blocks": prefix, "primary": None})
    return out


def build_lessons(pack: str) -> dict:
    cd = concepts_mod.build_concepts(pack, content=content_mod.content_atoms(pack))
    atoms_doc = build.load_atoms(pack)
    atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}

    # concept 只提供 atom→block 的映射；lesson 用完整 source blocks，API 块不能被丢掉
    atom_blocks: dict[tuple, set[str]] = defaultdict(set)
    module_title: dict[str, str] = {}
    for c in cd["concepts"]:
        module_title.setdefault(c["module"], c.get("source_title") or c["module"])
        for b in c.get("blocks", []):
            key = (b.get("start"), b.get("end"), b.get("kind"), b.get("qualname") or b.get("name"))
            atom_blocks[key].update(b.get("atoms", []))

    per_module: dict[str, dict] = {}
    for m in sorted(module_title):
        src = source.parse_module(m)
        blocks = []
        for b in src.get("blocks", []):
            key = (b.get("start"), b.get("end"), b.get("kind"), b.get("qualname") or b.get("name"))
            blocks.append({**b, "atoms": sorted(atom_blocks.get(key, set()))})
        per_module[m] = {"module": m, "title": module_title[m], "blocks": blocks,
                         "atoms": set().union(*(set(b["atoms"]) for b in blocks))}

    lessons: list[dict] = []
    for m, rec in sorted(per_module.items()):
        module_title = rec["title"] or m
        containers: dict[str, list[dict]] = defaultdict(list)
        for b in rec["blocks"]:
            containers[b.get("section") or module_title].append(b)
        grouped_atoms = {n for bs in containers.values() for b in bs for n in b["atoms"]}
        leftover = [n for n in rec["atoms"] if n not in grouped_atoms]
        for section, bs in containers.items():
            for c in _cluster_container(module_title, section if section != module_title else None, bs):
                blocks = sorted(c["blocks"], key=lambda x: x.get("start") or 0)
                for b in blocks:
                    b.setdefault("block_id", f"L{b.get('start') or 0:04d}-{b.get('end') or 0:04d}")
                names = sorted({n for b in blocks for n in b["atoms"]})
                kinds = {b.get("kind") for b in blocks}
                if names:
                    role = "concept"
                elif kinds & MAJOR:
                    role = "supporting_concept"
                elif kinds & API_KINDS:
                    role = "api"
                else:
                    role = "utility"
                if not blocks and not leftover:
                    continue
                lessons.append({
                    "module": m,
                    "title": c["title"],
                    "section": c["section"],
                    "primary": c.get("primary"),
                    "role": role,
                    "start": min((b.get("start") or 0) for b in blocks) if blocks else 0,
                    "end": max((b.get("end") or 0) for b in blocks) if blocks else 0,
                    "blocks": blocks,
                    "atoms": names or (leftover if c["title"] == module_title else []),
                    "module_title": module_title,
                })
    # 去重 module 内同名 title，用 start 稳定 id
    for l in lessons:
        l["id"] = f"{l['module']}#L{l['start']:04d}"
    return {
        "pack": pack,
        "modules": [{"module": m, "title": r["title"], "atoms": sorted(r["atoms"]),
                     "blocks": len(r["blocks"])} for m, r in sorted(per_module.items())],
        "lessons": lessons,
        "stats": {
            "modules": len(per_module),
            "lessons": len(lessons),
            "atoms": len({n for l in lessons for n in l["atoms"]}),
            "blocks": sum(len(r["blocks"]) for r in per_module.values()),
            "roles": {r: sum(1 for l in lessons if l["role"] == r)
                      for r in ("concept", "supporting_concept", "api", "utility")},
        },
    }


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.lessons")
    ap.add_argument("--pack", default="measure-area")
    ap.add_argument("--out", default=None)
    ap.add_argument("--limit", type=int, default=20)
    args = ap.parse_args(argv)
    d = build_lessons(args.pack)
    if args.out:
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"written: {p}")
    print(f"modules={d['stats']['modules']} lessons={d['stats']['lessons']} "
          f"blocks={d['stats']['blocks']} atoms={d['stats']['atoms']}")
    for l in d["lessons"][: args.limit]:
        print(f"  {l['module'].split('.')[-1]} :: {l['title']} · atoms={len(l['atoms'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
