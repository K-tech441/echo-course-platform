"""v2：从源码 block 构建 concept（教学单元候选）。

输入：atoms.json + source_index（source.parse_module）+ topics.assign。
输出：concepts.json，每个 concept 记录 blocks / atoms / module / source title。

原则：
- declaration 只做索引；block 是源码单位；concept 是教学单位；
- 同一 concept 内保留 block 的源码顺序；
- 没有源码块的 atom 进 module fallback concept，不静默丢。
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from . import build, config, content as content_mod, ilean, source, topics


def _load_source(module: str, cache_dir: Path | None = None) -> dict:
    if cache_dir:
        p = cache_dir / f"{module}.json"
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    return source.parse_module(module)


def _best_block(atom: str, blocks: list[dict]) -> dict | None:
    best = None
    for b in blocks:
        name = b.get("qualname") or b.get("name")
        if not name:
            continue
        if atom == name or atom.startswith(name + ".") or atom in (b.get("generated") or []):
            if best is None or len(name) > len((best.get("qualname") or best.get("name") or "")):
                best = b
    return best


def build_concepts(pack: str, source_dir: Path | None = None, content: set[str] | None = None) -> dict:
    atoms_doc = build.load_atoms(pack)
    if content is None:
        content = content_mod.content_atoms(pack)
    content = set(content)
    atoms = {a["fqn"]: a for a in atoms_doc["atoms"] if a["fqn"] in content}
    tmap = topics.assign(atoms_doc["atoms"], atoms_doc["edges"])
    by_module: dict[str, list[str]] = defaultdict(list)
    for a in atoms.values():
        by_module[a["module"]].append(a["fqn"])

    concepts: list[dict] = []
    for module, names in sorted(by_module.items()):
        try:
            src = _load_source(module, source_dir)
        except FileNotFoundError:
            src = {"blocks": [], "outline": []}
        blocks = src.get("blocks", [])
        # 可选：CommandDiff 探针的 exact fresh declarations，按命令区间挂回 block
        gpath = config.KNOWLEDGE / "generated" / f"{module}.json"
        gen_atom: dict[str, dict] = {}
        if gpath.exists():
            gd = json.loads(gpath.read_text(encoding="utf-8"))
            for cmd in gd.get("commands", []):
                cs, ce = cmd.get("start", 0), cmd.get("stop", 0)
                best_ov, best_b = 0, None
                for cand in blocks:
                    bs, be = cand.get("start") or 0, cand.get("end") or 0
                    ov = max(0, min(ce, be) - max(cs, bs) + 1)
                    if ov > best_ov:
                        best_ov, best_b = ov, cand
                if best_b is None or best_ov <= 0:
                    continue
                fresh = cmd.get("fresh") or []
                best_b["generated"] = sorted(set(best_b.get("generated", [])) | set(fresh))
                best_b["generated_kind"] = cmd.get("kind")
                for n in fresh:
                    gen_atom[n] = best_b
        outline = src.get("outline", [])
        title = outline[0]["title"] if outline else ""
        sections = sorted({b.get("section") for b in blocks if b.get("section")})
        # 作者 outline 有多个 section 时，section 就是教学切分；只有一个时回退 topic。
        use_section = len(sections) > 1
        rule = "doc_section" if use_section else "overview_or_name"
        # atom → block：优先用 .ilean 的 cmd 行号落在哪个 block；名字匹配只做兜底
        decl_ranges = ilean.declarations(module)
        atom_block: dict[str, dict] = {}
        for n in names:
            info = decl_ranges.get(n)
            b = gen_atom.get(n)
            if b is None and info:
                # .ilean 的 cmd range 可能包含 docstring/attribute；按行区间重叠取最大的 block
                cs, ce = info["cmd"]
                cmd_start, cmd_end = cs[0] + 1, ce[0] + 1
                best_ov, best_b = 0, None
                for cand in blocks:
                    bs, be = cand.get("start") or 0, cand.get("end") or 0
                    ov = max(0, min(cmd_end, be) - max(cmd_start, bs) + 1)
                    if ov > best_ov:
                        best_ov, best_b = ov, cand
                if best_b is not None and best_ov > 0:
                    b = best_b
            if b is None:
                b = _best_block(n, blocks)
            if b:
                atom_block[n] = b
        # 按 concept 标签分组；没有标签的用 block head/module 兜底
        groups: dict[str, list[str]] = defaultdict(list)
        for n in names:
            t = tmap.get(n) or {}
            if use_section:
                b = atom_block.get(n) or {}
                label = b.get("section") or t.get("concept") or b.get("name") or module
            else:
                label = t.get("concept") or (atom_block.get(n) or {}).get("name") or module
            groups[label].append(n)
        for label, members in groups.items():
            bs = []
            seen = set()
            for n in members:
                b = atom_block.get(n)
                key = (b.get("start"), b.get("end"), b.get("kind"), b.get("name")) if b else ("missing", n)
                if key in seen:
                    continue
                seen.add(key)
                if b:
                    bs.append({
                        "kind": b.get("kind"), "name": b.get("name"),
                        "qualname": b.get("qualname"),
                        "start": b.get("start"), "end": b.get("end"),
                        "attrs": b.get("attrs", []), "fields": b.get("fields", []),
                        "generated": b.get("generated", []), "flags": b.get("flags", []),
                        "generated_kind": b.get("generated_kind"),
                        "section": b.get("section"),
                        "scope_section": b.get("scope_section"),
                        "to_additive": b.get("to_additive"),
                        "deriving": b.get("deriving", []),
                        "atoms": [x for x in members if atom_block.get(x) is b],
                    })
            concepts.append({
                "id": f"{module}#{label}",
                "module": module,
                "label": label,
                "section": label if use_section else None,
                "rule": rule,
                "scope_sections": sorted({b.get("scope_section") for b in blocks if b.get("scope_section")}),
                "source_title": title,
                "atoms": members,
                "blocks": sorted(bs, key=lambda x: (x.get("start") or 0)),
                "unmapped_atoms": [n for n in members if n not in atom_block],
            })

    # concept 级依赖：atom A/B 边跨 concept
    atom_concept = {}
    for c in concepts:
        for n in c["atoms"]:
            atom_concept[n] = c["id"]
    edges = []
    for e in atoms_doc["edges"]:
        a, b = atom_concept.get(e["src"]), atom_concept.get(e["dst"])
        if a and b and a != b:
            edges.append({"src": a, "dst": b, "layers": sorted(set(e.get("layers", [])))})
    # 去重合并 layers
    merged: dict[tuple[str, str], set[str]] = defaultdict(set)
    for e in edges:
        merged[(e["src"], e["dst"])].update(e["layers"])
    edges = [{"src": a, "dst": b, "layers": sorted(v)} for (a, b), v in sorted(merged.items())]

    return {
        "pack": pack,
        "modules": len(by_module),
        "concepts": concepts,
        "edges": edges,
        "stats": {
            "concepts": len(concepts),
            "blocks": sum(len(c["blocks"]) for c in concepts),
            "atoms": len(atoms),
            "unmapped_atoms": sum(len(c["unmapped_atoms"]) for c in concepts),
            "concept_edges": len(edges),
        },
    }


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.concepts")
    ap.add_argument("--pack", default="measure-area")
    ap.add_argument("--out", default=None)
    ap.add_argument("--source-dir", default=None)
    args = ap.parse_args(argv)
    data = build_concepts(args.pack, Path(args.source_dir) if args.source_dir else config.KNOWLEDGE / "source")
    text = json.dumps(data, ensure_ascii=False, indent=1)
    if args.out:
        p = Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text + "\n", encoding="utf-8")
        print(f"written: {p}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
