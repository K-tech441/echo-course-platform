"""把单元 JSON 渲染成双轨 Markdown（渲染层不产生新内容，只排版）。"""

from __future__ import annotations

from pathlib import Path

from . import config


def _prov_note(p: dict) -> str:
    k = p.get("kind")
    if k == "docstring":
        return f"docstring `{p['file']}:{p['lines'][0]}-{p['lines'][1]}` `{p['hash']}`"
    if k == "module_doc":
        return f"module doc `{p['file']}:{p['lines'][0]}-{p['lines'][1]}`"
    if k == "sig":
        return f"签名 `{p['fqn']}` `{p['sig_hash']}`"
    if k == "yaml":
        return f"yaml `{p.get('file')}` {p.get('area', '')} {p.get('concept', '')}".strip()
    if k == "downstream":
        return f"下游计数 `{p.get('atom')}` = {p.get('value')}"
    if k == "generated":
        return "生成的连接性散文"
    return str(p)


def render_unit(unit: dict, atoms: dict) -> str:
    a = atoms.get(unit["atom"], {})
    secs = unit.get("sections", {})
    out: list[str] = []
    title = secs.get("statement", {}).get("title") or a.get("nl", {}).get("term") or unit["atom"]
    out.append(f"# {unit['unit']} · {title}")
    out.append("")
    out.append(f"> `{a.get('fqn', unit['atom'])}` · `{a.get('module', '?')}` · {a.get('kind', '?')} · "
               f"sig `{a.get('sig_hash', '?')}` · rank {a.get('rank', '?')}"
               + (" · **文档债**" if a.get("doc_debt") else ""))
    out.append("")
    mot = secs.get("motivation", {})
    if mot.get("text"):
        out.append("## 1. 为什么讲它")
        out.append("")
        out.append(mot["text"])
        if mot.get("provenance"):
            out.append("")
            out.append("来源：" + "；".join(_prov_note(p) for p in mot["provenance"]))
        out.append("")
    st = secs.get("statement", {})
    out.append("## 2. 陈述（双轨）")
    out.append("")
    out.append("**散文**：" + st.get("prose", ""))
    out.append("")
    out.append("**符号**：")
    out.append("")
    out.append("```latex")
    out.append(st.get("symbols", ""))
    out.append("```")
    out.append("")
    hyps = secs.get("hypotheses", [])
    if hyps:
        out.append("## 3. 假设拆解")
        out.append("")
        out.append("| # | binder | Lean 里的样子 | 它排除了什么 | 去掉会怎样 |")
        out.append("|---|---|---|---|---|")
        for h in hyps:
            idx = h.get("binder")
            idx_s = "定义内" if idx is None else str(idx)
            lean_cell = f"${h.get('lean', '')}$" if h.get("math") else f"`{h.get('lean', '')}`"
            name_cell = f"${h.get('name', '')}$" if h.get("name_math") else f"`{h.get('name', '')}`"
            out.append(f"| {idx_s} | {name_cell} | {lean_cell} | {h.get('prose', '')} | {h.get('drop_example', '')} |")
        out.append("")
    cps = secs.get("concepts", [])
    if cps:
        out.append("## 4. 概念回指")
        out.append("")
        for c in cps:
            out.append(f"- **{c.get('term')}** → `{c.get('pointer')}`")
        out.append("")
    sk = secs.get("skeleton", [])
    if sk:
        out.append("## 5. 证明骨架")
        out.append("")
        for s in sk:
            tag = "（可跳过）" if s.get("optional") else ""
            out.append(f"{s.get('step')}. {s.get('claim')} —— 依据：{', '.join('`'+b+'`' for b in s.get('by', []))}{tag}")
        out.append("")
    code = secs.get("lean", {}).get("code")
    if code:
        out.append("## 6. Lean 对照")
        out.append("")
        out.append("```lean")
        out.append(code)
        out.append("```")
        out.append("")
    exs = secs.get("exercises", [])
    if exs:
        out.append("## 7. 练习")
        out.append("")
        for e in exs:
            out.append(f"**{e.get('id')}**（{e.get('kind')} / {e.get('checker')}）：{e.get('prompt')}")
            out.append("")
    ck = secs.get("checklist", [])
    if ck:
        out.append("## 8. 自检")
        out.append("")
        for c in ck:
            out.append(f"- [ ] {c}")
        out.append("")
    return "\n".join(out)


def render_pack(pack: str) -> list[Path]:
    import json

    base = config.pack_dir(pack)
    atoms_doc = json.loads((base / "atoms.json").read_text(encoding="utf-8"))
    atoms = {a["id"]: a for a in atoms_doc["atoms"]}
    outdir = base / "render"
    outdir.mkdir(exist_ok=True)
    written = []
    for p in sorted((base / "units").glob("*.json")):
        unit = json.loads(p.read_text(encoding="utf-8"))
        md = render_unit(unit, atoms)
        target = outdir / f"{unit['unit']}.md"
        target.write_text(md, encoding="utf-8")
        written.append(target)
    return written
