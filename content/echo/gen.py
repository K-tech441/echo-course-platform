"""从 plan 的前 N 个内容原子生成「单元骨架」草稿。

只填**机械可填**的部分：原子指针、签名/doc provenance、binder 表（空 prose）、
概念回指（前置指针）、`#check` 片段；散文/骨架/练习留 TODO。
草稿写到 `packs/<pack>/drafts/`，不进 `units/`（gate 不会检查未完成的草稿）。
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import build, concepts as concepts_mod, config, content as content_mod, plan_order as plan_order_mod, spec as spec_mod


def _next_id(base: Path) -> int:
    ids = []
    for d in (base / "units", base / "drafts"):
        if d.exists():
            for p in d.glob("*.json"):
                if re.fullmatch(r"\d{4}", p.stem):
                    ids.append(int(p.stem))
    return max(ids, default=0) + 1


def _clean_binder(name: str | None, i: int) -> str:
    if not name or "_hyg" in name or "._@" in name or name.startswith("inst."):
        return f"arg{i}"
    return name


def _v3_meta(pack: str, atoms: list[str]) -> dict:
    p3 = config.pack_dir(pack) / "plan_v3.json"
    if not p3.exists():
        return {}
    d = json.loads(p3.read_text(encoding="utf-8"))
    lessons = d.get("lessons", [])
    hits = [l for l in lessons if set(l.get("atoms", [])) & set(atoms)]
    if not hits:
        return {}
    hits.sort(key=lambda l: (l.get("start") or 0, l.get("end") or 0))
    blocks = []
    for l in hits:
        blocks.extend(b.get("block_id") for b in l.get("blocks", []) if b.get("block_id"))
    return {
        "schema_version": "v3",
        "modules": sorted({l["module"] for l in hits}),
        "lesson_ids": [l["id"] for l in hits],
        "covered_blocks": list(dict.fromkeys(blocks)),
        "plan_order": min(lessons.index(l) for l in hits),
        "source_range": {"start": min(l.get("start") or 0 for l in hits),
                         "end": max(l.get("end") or 0 for l in hits)},
    }


def draft_units(pack: str, limit: int = 10, concept: str | None = None) -> list[Path]:
    atoms_doc = build.load_atoms(pack)
    atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}
    order = plan_order_mod.atom_order(pack)
    if not order:
        order = sorted(content_mod.content_atoms(pack))
    plan = {"order": order, "source": "plan_v3"}
    base = config.pack_dir(pack)
    outdir = base / "drafts"
    outdir.mkdir(exist_ok=True)
    existing_units = set()
    for folder in ("units", "drafts"):
        for p in (base / folder).glob("*.json"):
            try:
                u = json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            existing_units.add(u.get("atom"))
            existing_units.update(u.get("covered_atoms", []))
    if concept:
        cd = concepts_mod.build_concepts(pack)
        hits = [c for c in cd["concepts"] if c["id"] == concept or c["label"] == concept]
        if not hits:
            raise KeyError(f"concept 不存在：{concept}")
        c = hits[0]
        groups = [] if any(a in existing_units for a in c["atoms"]) else [c["atoms"]]
    else:
        groups = [[n] for n in plan["order"] if n not in existing_units]
    n = _next_id(base)
    written = []
    for group in groups[:limit]:
        fqn = group[0]
        a = atoms[fqn]
        prov_mot = []
        md = a["doc"].get("module_doc")
        if md:
            prov_mot.append({"kind": "module_doc", "file": md["file"], "lines": md["lines"], "hash": md["hash"]})
        if a["downstream"].get("lexical_hosts"):
            prov_mot.append({"kind": "downstream", "atom": fqn,
                             "value": a["downstream"]["lexical_hosts"], "scope": "lexical"})
        prov_stmt = [{"kind": "sig", "fqn": fqn, "sig_hash": a["sig_hash"]}]
        ds = a["doc"].get("docstring")
        if ds:
            prov_stmt.append({"kind": "docstring", "file": ds["file"], "lines": ds["lines"], "hash": ds["hash"]})
        binders = [{**b, "name": _clean_binder(b.get("name"), i)}
                   for i, b in enumerate(a.get("binders", []))]
        unit = {
            "unit": f"{n:04d}",
            "atom": fqn,
            "covered_atoms": group,
            "sig_hash": a["sig_hash"],
            "spec": spec_mod.empty_spec(fqn, a.get("kind", "def"), binders),
            "prereqs_used": [p["atom"] for p in a["prereqs"]][:8],
            "forward_refs": [],
            "sections": {
                "motivation": {"text": "TODO", "provenance": prov_mot},
                "statement": {
                    "title": a["nl"].get("term") or fqn.split(".")[-1],
                    "prose": "TODO",
                    "symbols": "TODO",
                    "provenance": prov_stmt,
                },
                "hypotheses": [
                    {"binder": i, "name": b["name"], "lean": "TODO",
                     "prose": "", "drop_example": None, "role": "TBD"}
                    for i, b in enumerate(binders)
                ],
                "concepts": [
                    {"term": p["atom"].split(".")[-1], "pointer": p["atom"]}
                    for p in a["prereqs"][:6]
                ],
                "skeleton": [],
                "lean": {"preamble": "", "code": f"#check {fqn}", "compiles": False},
                "exercises": [],
                "checklist": [],
            },
            "todo": [
                "spec.claims（先列 D/M/P/I/E，再写散文）",
                "spec.definitional_choice / hypotheses[].witness / examples / proof",
                "spec.exercises（含 checker）与 spec.polish（thread/transitions/terms）",
                "motivation.text", "statement.prose", "statement.symbols",
                "hypotheses[].prose", "hypotheses[].drop_example",
                "skeleton（proof 步必须引用含 B 的边）", "exercises", "checklist",
            ],
            "status": "draft",
        }
        unit.update(_v3_meta(pack, group))
        p = outdir / f"{unit['unit']}.json"
        p.write_text(json.dumps(unit, ensure_ascii=False, indent=1), encoding="utf-8")
        written.append(p)
        n += 1
    return written
