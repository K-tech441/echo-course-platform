"""Merge base.json + teach.json → lecture.json → lecture.md。

事实源是 JSON；Markdown 只是渲染物。这样 teach 可以按 block id 精确插入，
不依赖 §k 或行号。
"""

from __future__ import annotations

import json
from pathlib import Path


def _load(p: str | Path) -> dict:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def merge(base: dict, teach: dict) -> dict:
    blocks = list(base.get("blocks") or [])
    ids = [b.get("id") for b in blocks]
    if len(ids) != len(set(ids)):
        raise ValueError("base block id 重复")
    comments = list(teach.get("comments") or [])
    sections = {s["id"]: s for s in (base.get("sections") or [])}
    sec_blocks: dict[str, list[str]] = {}
    for b in blocks:
        if b.get("section"):
            sec_blocks.setdefault(b["section"], []).append(b["id"])
    by_target: dict[str, list[dict]] = {}
    module_comments = []
    for c in comments:
        t = c.get("target")
        if t == "@module":
            module_comments.append(c)
            continue
        if t in sections:
            ids_ = sec_blocks.get(t, [])
            if not ids_:
                raise ValueError(f"section {t} 没有 block")
            t = ids_[0] if c.get("placement") != "after" else ids_[-1]
            c = {**c, "target": t}
        if t not in ids:
            raise ValueError(f"commentary {c.get('id')} 的 target 不在 base：{t}")
        by_target.setdefault(t, []).append(c)
    items = [{"kind": "commentary", "ref": c["id"]} for c in module_comments]
    for b in blocks:
        bid = b["id"]
        cs = by_target.pop(bid, [])
        for c in cs:
            if c.get("placement") == "before":
                items.append({"kind": "commentary", "ref": c["id"]})
        items.append({"kind": "base", "ref": bid})
        for c in cs:
            if c.get("placement") == "after":
                items.append({"kind": "commentary", "ref": c["id"]})
            elif c.get("placement") == "inline":
                items.append({"kind": "commentary", "ref": c["id"], "inline_of": bid})
    if by_target:
        raise ValueError(f"有 commentary 未落位：{sorted(by_target)}")
    return {"schema": "echo-lecture/v1", "module": base.get("module", ""),
            "items": items}


def _proof(b: dict) -> str:
    p = b.get("proof") or {}
    if not p:
        return ""
    tag = p.get("provenance", "")
    return f"\n\n*证明（{tag}）.* {p.get('body','')}\n"


def _cell(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", "<br>")


def render(lecture: dict, base: dict, teach: dict) -> str:
    bmap = {b["id"]: b for b in base.get("blocks") or []}
    cmap = {c["id"]: c for c in teach.get("comments") or []}
    sections = {s["id"]: s for s in (base.get("sections") or [])}
    subsections = {s["id"]: s for s in (base.get("spine_sections") or [])}
    out = [f"# {base.get('module','')}"]
    if base.get("notation"):
        out += ["", "## 记号", "", "| 记号 | 含义 |", "|---|---|"]
        out += [f"| {_cell(n['symbol'])} | {_cell(n['meaning'])} |" for n in base["notation"]]
    current_section = None
    current_sub = None
    for it in lecture["items"]:
        if it["kind"] == "commentary":
            if it.get("inline_of"):
                continue
            c = cmap[it["ref"]]
            if c.get("target") == "@module":
                out += ["", f"> **{c['kind']}（{c['id']}）.** {c['body']}"]
            else:
                out += ["", f"> **{c['kind']}（{c['id']}）.** {c['body']}"]
            continue
        b = bmap[it["ref"]]
        sec = b.get("section")
        if sec and sec != current_section:
            s = sections.get(sec, {"id": sec, "title": ""})
            out += ["", f"## {sec} · {s.get('title','')}"]
            current_section = sec
            current_sub = None
        sub = b.get("spine_section")
        if sub and sub != current_sub:
            ss = subsections.get(sub, {"id": sub, "title": ""})
            out += ["", f"### {sub} · {ss.get('title','')}"]
            current_sub = sub
        level = "####" if sub else ("###" if sec else "##")
        title = b.get("title") or b.get("id")
        out += ["", f'{level} {b["id"]} · {title}', f'<a id="{b["id"]}"></a>', ""]
        if b.get("declarations"):
            ds = []
            for d in b["declarations"]:
                role = d.get("role", "")
                ds.append(f"{d.get('symbol','')}：{d.get('type','')}" + (f"（{role}）" if role else ""))
            out += ["", "**设定.** " + "；".join(ds)]
        if b.get("steps"):
            for s in b["steps"]:
                k = s.get("kind", "note")
                if s.get("formula"):
                    if k == "declare":
                        t = f"**声明** {s.get('formula','')}" + (f"（{s.get('role','')}）" if s.get("role") else "")
                    elif k == "assume":
                        t = f"**假设 [{s.get('label', s.get('id',''))}]** {s.get('formula','')}"
                    elif k == "define":
                        t = f"**定义** {s.get('formula','')}"
                    elif k == "claim":
                        t = f"**命题** {s.get('formula','')}"
                    elif k == "infer":
                        ps = ", ".join(s.get("premises") or [])
                        r = s.get("rule")
                        rs = r if isinstance(r, str) else (r or {}).get("label", "")
                        t = f"**推理** {ps} ⊢ {s.get('formula','')}（{rs}）"
                    elif k == "compute":
                        r = s.get("rule")
                        rs = r if isinstance(r, str) else (r or {}).get("label", "")
                        t = f"**计算** {s.get('formula','')}" + (f"（{rs}）" if rs else "")
                    else:
                        t = f"**注** {s.get('body','')}"
                elif k == "declare":
                    t = f"**声明** {s.get('symbol','')} : {s.get('type','')}"
                elif k == "assume":
                    t = f"**假设 [{s.get('label', s.get('id',''))}]** {s.get('statement','')}"
                elif k == "define":
                    t = f"**定义** {s.get('term','')} := {s.get('body','')}"
                elif k == "claim":
                    t = f"**命题** {s.get('statement','')}"
                elif k == "infer":
                    ps = ", ".join(s.get("premises") or [])
                    t = f"**推理** {ps} ⊢ {s.get('conclusion','')}（{s.get('rule','')}）"
                elif k == "compute":
                    t = f"**计算** {s.get('lhs','')} = {s.get('rhs','')}（{s.get('justification','')}）"
                else:
                    t = f"**注** {s.get('body','')}"
                out += [f"- {t}"]
        else:
            if b.get("statement"):
                out += ["**陈述.** " + b["statement"]]
            f = b.get("formal") or {}
            if f:
                out += ["", "**形式表述.**"]
                if f.get("context"):
                    out += ["- 上下文：" + "；".join(f["context"])]
                if f.get("quantifiers"):
                    out += ["- 量词："]
                    for i, q in enumerate(f["quantifiers"]):
                        out += ["  " * (i + 1) + f"- {q}"]
                for h in f.get("hypotheses") or []:
                    tail = f"（witness: {h['witness']}）" if h.get("witness") else ""
                    out += [f"- 假设 {h.get('id','')}：{h.get('text','')}{tail}"]
                out += ["- 结论：" + f.get("conclusion", "")]
            if b.get("body"):
                out += ["", b["body"]]
        proof = b.get("proof") or {}
        if not b.get("steps") and proof.get("steps"):
            out += ["", "| 步 | 断言 | 依据 | 规则 |", "|---|---|---|---|"]
            for i, st in enumerate(proof["steps"], 1):
                out += [f"| {i} | {_cell(st.get('claim',''))} | {_cell(','.join(st.get('from') or []))} | {_cell(st.get('rule',''))} |"]
        for c in [c for c in cmap.values()
                  if c.get("target") == b["id"] and c.get("placement") == "inline"]:
            out += ["", f"> **{c['kind']}（{c['id']}）.** {c['body']}"]
        if not b.get("steps"):
            out += [_proof(b)]
    return "\n".join(out).rstrip() + "\n"


def run(base_path: str | Path, teach_path: str | Path,
        out_md: str | Path, out_json: str | Path | None = None) -> dict:
    base = _load(base_path)
    teach = _load(teach_path)
    lecture = merge(base, teach)
    text = render(lecture, base, teach)
    Path(out_md).write_text(text, encoding="utf-8")
    if out_json:
        Path(out_json).write_text(json.dumps(lecture, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"lecture": lecture, "blocks": len(base.get("blocks") or []),
            "comments": len(teach.get("comments") or []), "out": str(out_md)}
