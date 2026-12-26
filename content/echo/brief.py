"""讲义生成 brief：把一个原子的可引用材料、依赖、课程位置、类型模板打包。

用途：生成讲义时不再让模型自己检索/回忆；brief 里只有 D/M/P 原文与结构，
模型在此基础上写 spec 与 sections，最后跑 `echo spec`。
"""

from __future__ import annotations

import json

from . import build, config, concepts as concepts_mod, plan_order as plan_order_mod, segment_graph as segment_graph_mod


TEMPLATES_PATH = config.ROOT / "prompts" / "templates.json"
TEMPLATES = json.loads(TEMPLATES_PATH.read_text(encoding="utf-8")) if TEMPLATES_PATH.exists() else {}


def _type_of(kind: str) -> str:
    return "theorem" if kind in {"theorem", "lemma"} else "definition"


def build_brief(pack: str, unit: str | None = None, atom: str | None = None,
                concept: str | None = None) -> dict:
    atoms_doc = build.load_atoms(pack)
    atoms = {a["fqn"]: a for a in atoms_doc["atoms"]}
    covered: list[str] = []
    concept_doc = None
    if concept:
        cd = concepts_mod.build_concepts(pack)
        hits = [c for c in cd["concepts"] if c["id"] == concept or c["label"] == concept]
        if not hits:
            raise KeyError(f"concept 不存在：{concept}")
        concept_doc = hits[0]
        covered = list(concept_doc["atoms"])
        atom = covered[0] if covered else None
    elif unit:
        up = config.pack_dir(pack) / "units" / f"{unit}.json"
        if not up.exists():
            raise FileNotFoundError(f"unit 不存在：{up}")
        u = json.loads(up.read_text(encoding="utf-8"))
        atom = u["atom"]
        covered = list(u.get("covered_atoms") or [atom])
    if not atom or atom not in atoms:
        raise KeyError(f"原子不在 pack 里：{atom}")
    if not covered:
        covered = [atom]
    a = atoms[atom]
    order = plan_order_mod.atom_order(pack)
    pos = order.index(atom) if atom in order else -1
    prev = order[max(0, pos - 3):pos] if pos > 0 else []
    nxt = order[pos + 1:pos + 4] if pos >= 0 else []
    branch = {}
    bp = config.pack_dir(pack) / "branch.json"
    if bp.exists():
        branch = json.loads(bp.read_text(encoding="utf-8"))
    doc = a.get("doc", {})
    ds = doc.get("docstring")
    md = doc.get("module_doc")
    details = []
    for n in covered:
        x = atoms.get(n)
        if not x:
            continue
        d = x.get("doc", {})
        details.append({
            "atom": n, "kind": x.get("kind"), "sig_hash": x.get("sig_hash"),
            "docstring": d.get("docstring"), "module_doc": d.get("module_doc"),
            "binders": x.get("binders", []), "prereqs": x.get("prereqs", []),
        })
    graph_position = None
    graph = segment_graph_mod.load(pack)
    if graph:
        for n in graph.get("nodes", {}).values():
            if atom in (n.get("atoms") or []):
                graph_position = n
                break
    return {
        "pack": pack, "unit": unit, "atom": atom,
        "concept": concept_doc["id"] if concept_doc else concept,
        "concept_blocks": concept_doc.get("blocks", []) if concept_doc else [],
        "covered_atoms": covered,
        "atoms_detail": details,
        "kind": a.get("kind"), "type": _type_of(a.get("kind", "")),
        "module": a.get("module"), "sig_hash": a.get("sig_hash"),
        "graph_position": graph_position,
        "docstring": ds,
        "module_doc": md,
        "binders": a.get("binders", []),
        "prereqs": a.get("prereqs", []),
        "downstream": a.get("downstream", {}),
        "plan": {"prev": prev, "next": nxt, "pos": pos, "len": len(order)},
        "learner": {
            "known": branch.get("learner", {}).get("known", []),
            "frontier": [e.get("atom") for e in branch.get("frontier", []) if e.get("atom")],
        },
        "template": TEMPLATES[_type_of(a.get("kind", ""))],
        "contract": "prompts/lesson.md",
        "spec_check": f"echo spec --pack {pack}" + (f" --unit {unit}" if unit else " --unit <新单元号>"),
    }


def to_markdown(b: dict) -> str:
    lines = [
        f"# 讲义生成 brief · {b['pack']}/{b.get('unit') or b['atom']}",
        "",
        "## 0. 任务",
        "",
        "按 `prompts/lesson.md` 生成 `spec` + `sections`；"
        "每个 fact claim 必须有 prose + formal 两列（formal 是数学记号，不是 Lean）；"
        "先 spec 后散文，最后做一次独立 polish；零表述追问。生成后跑：",
        "",
        "```powershell",
        b["spec_check"],
        "```",
        "",
        f"## 1. 原子",
        "",
        f"- `{b['atom']}` · kind=`{b['kind']}` · type=`{b['type']}`",
        f"- module: `{b['module']}`",
        f"- sig_hash: `{b['sig_hash']}`",
        f"- covered_atoms: " + ", ".join(f"`{x}`" for x in b.get("covered_atoms", [])),
        "",
        "## 2. 可引用原文（逐字引用；引用时带 pointer）",
        "",
    ]
    seen_md = set()
    for d in b.get("atoms_detail", []):
        lines.append(f"### {d['atom']}")
        lines.append("")
        ds = d.get("docstring")
        if ds:
            lines += [
                f"- docstring · `{ds['file']}:{ds['lines'][0]}-{ds['lines'][1]}` · `{ds['hash']}`",
                "", "```text", ds["text"].strip(), "```", "",
            ]
        else:
            lines += ["- docstring：文档债（只能由签名与模块文档支撑）", ""]
        md = d.get("module_doc")
        if md and md.get("hash") not in seen_md:
            seen_md.add(md.get("hash"))
            lines += [
                f"- module_doc · `{md['file']}:{md['lines'][0]}-{md['lines'][1]}` · `{md['hash']}`",
                "", "```text", md["text"].strip(), "```", "",
            ]

    lines += ["## 3. binders（假设拆解的对象）", ""]
    for d in b.get("atoms_detail", []):
        lines.append(f"### {d['atom']}")
        for i, x in enumerate(d.get("binders", [])):
            lines.append(f"{i}. `{x.get('name')}` · {x.get('info')}")
        lines.append("")
    lines += ["", "## 4. 依赖（A=陈述层，B=证明层）", ""]
    for p in b.get("prereqs", []):
        layers = "+".join(p.get("layers", []))
        lines.append(f"- `{p['atom']}` [{layers}] — {p.get('why', '')}")
    d = b.get("downstream", {})
    if d:
        lines += ["", f"下游：closure={d.get('count')} · lexical_hosts={d.get('lexical_hosts')} "
                       f"· 覆盖率={d.get('coverage')}"]

    lines += ["", "## 5. 课程位置", ""]
    p = b["plan"]
    lines.append(f"- 前：" + (", ".join(f"`{x}`" for x in p["prev"]) or "（开头）"))
    lines.append(f"- 后：" + (", ".join(f"`{x}`" for x in p["next"]) or "（结尾）"))
    lines.append(f"- 位置：{p['pos']}/{p['len']}")

    gp = b.get("graph_position")
    if gp:
        lines += ["", "## 5.1 源码索引位置（可计算，不是 unit 边界）", "",
                  f"- node: `{gp['id']}`",
                  f"- module: `{gp['module']}`",
                  f"- section: `{gp.get('section') or '(none)'}`",
                  f"- order: {gp.get('order')}",
                  f"- role: **{gp.get('role')}** · main_path={gp.get('main_path')}",
                  f"- features: decls={gp['features'].get('decl_count')} · "
                  f"primary={gp['features'].get('primary_count')} · "
                  f"atoms={gp['features'].get('content_atoms')} · "
                  f"downstream={gp['features'].get('downstream')} · "
                  f"cross_module={gp['features'].get('cross_module')}",
                  f"- prereq: " + (", ".join(f"`{x}`" for x in gp.get("prereqs", [])) or "无"),
                  f"- used_by: " + (", ".join(f"`{x}`" for x in (gp.get("used_by") or [])[:8]) or "无") +
                  (f" … (+{len(gp.get('used_by') or []) - 8})" if len(gp.get("used_by") or []) > 8 else "")]

    lines += ["", "## 6. 学员", ""]
    l = b["learner"]
    lines.append("- known: " + (", ".join(f"`{x}`" for x in l["known"]) or "无"))
    lines.append("- frontier: " + (", ".join(f"`{x}`" for x in l["frontier"]) or "无"))

    lines += ["", "## 7. 类型模板", ""]
    lines += [f"- {x}" for x in b["template"]]

    lines += [
        "", "## 8. 输出前自检", "",
        "- [ ] 事实 claim 都有 D/M/P；I 没有被写成 mathlib 原话",
        "- [ ] 定义有备选与代价；定理每个假设有 witness",
        "- [ ] 至少有 example + non_example；练习有 answer + checker",
        "- [ ] polish：thread / transitions≥3 / terms≥3 / 伏笔回收",
        "- [ ] 跑 `echo spec` 无 fail",
    ]
    return "\n".join(lines)
