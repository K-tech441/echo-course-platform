"""Render lecture IR to semantic HTML + KaTeX."""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

KATEX_SRC = Path(__file__).resolve().parents[1] / ".tmp-katex" / "package" / "dist"

CSS = r"""
:root{
  --bg:#fbfaf7; --paper:#fff; --ink:#202124; --muted:#6b7280;
  --line:#e5e1d8; --accent:#8b5e34; --accent2:#2563eb;
  --def:#2563eb; --thm:#059669; --lem:#7c3aed; --proof:#6b7280;
  --warn:#dc2626; --why:#2563eb; --ex:#9333ea; --aside:#6b7280;
  --ex-bg:#faf5ff; --warn-bg:#fef2f2; --why-bg:#eff6ff;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:"Noto Serif SC","Source Han Serif SC","Songti SC",serif;
  line-height:1.85;font-size:17px}
a{color:var(--accent2);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:28px 24px 80px}
header.top{display:flex;justify-content:space-between;gap:20px;align-items:flex-start;
  border-bottom:2px solid var(--line);padding-bottom:16px;margin-bottom:24px}
header.top h1{font-size:1.7rem;margin:0;line-height:1.3}
.back{border:1px solid var(--line);background:var(--paper);color:var(--accent2);border-radius:8px;
  padding:5px 10px;cursor:pointer;font:inherit;font-size:.84rem}
header.top .meta{color:var(--muted);font-size:.86rem;margin-top:6px}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 270px;gap:36px}
nav.toc{position:sticky;top:18px;align-self:start;max-height:calc(100vh - 36px);
  overflow:auto;border-left:1px solid var(--line);padding-left:16px;font-size:.86rem}
nav.toc h2{font-size:.8rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
nav.toc ul{list-style:none;padding:0;margin:0}
nav.toc li{margin:.28rem 0}
nav.toc .sub{padding-left:12px;color:var(--muted)}
main{min-width:0}
section.chapter{margin:48px 0 16px;border-top:1px solid var(--line);padding-top:18px}
section.chapter>h2{font-size:1.25rem;margin:0 0 14px;color:var(--accent)}
section.sub{margin:26px 0 8px}
section.sub>h3{font-size:1.05rem;margin:0 0 10px;color:#374151}
article.block{background:var(--paper);border:1px solid var(--line);border-radius:10px;
  padding:18px 20px;margin:16px 0 18px;box-shadow:0 1px 2px rgba(0,0,0,.03)}
article.block>header{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;
  border-bottom:1px dashed var(--line);padding-bottom:8px;margin-bottom:10px}
.badge{font-size:.75rem;font-weight:700;letter-spacing:.05em;padding:2px 8px;border-radius:999px;
  background:#f3f4f6;color:#374151}
.block-definition .badge{background:#eff6ff;color:var(--def)}
.block-theorem .badge{background:#ecfdf5;color:var(--thm)}
.block-lemma .badge{background:#f5f3ff;color:var(--lem)}
.block-proposition .badge{background:#ecfdf5;color:var(--thm)}
.block-corollary .badge{background:#ecfdf5;color:var(--thm)}
.block-example .badge{background:var(--ex-bg);color:var(--ex)}
.block-counterexample .badge{background:var(--warn-bg);color:var(--warn)}
.block-note .badge{background:#f9fafb;color:var(--muted)}
.block h4{margin:0;font-size:1.02rem;line-height:1.45}
.block .anchor{margin-left:auto;color:#9ca3af;font-size:.8rem}
.setup,.declarations{font-size:.92rem;color:#374151;background:#faf9f6;border:1px solid var(--line);
  border-radius:8px;padding:10px 12px;margin:10px 0}
.setup b,.declarations b{color:var(--accent)}
.statement{margin:10px 0}
.formal{border-left:4px solid #d1d5db;background:#fcfcfb;padding:8px 14px;margin:12px 0;font-size:.93rem}
.formal .label{font-weight:700;color:#4b5563;margin-bottom:4px}
.formal dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 12px;margin:0}
.formal dt{font-weight:600;color:#4b5563}
.formal dd{margin:0}
.formal ol.quant{margin:0;padding-left:1.2em}
.body{margin:10px 0}
.steps{display:flex;flex-direction:column;gap:4px;margin:10px 0}
.step{display:grid;grid-template-columns:2.2em 4.2em minmax(0,1fr);gap:6px;align-items:baseline;
  border-bottom:1px dotted #e5e7eb;padding:5px 2px;font-size:.94rem}
.step:last-child{border-bottom:none}
.step-no{color:#9ca3af;font-size:.74rem;text-align:right;font-variant-numeric:tabular-nums}
.step-kind{font-size:.72rem;font-weight:700;letter-spacing:.04em;color:#6b7280}
.step-body{min-width:0}
.step-declare .step-body,.step-define .step-body{font-family:"Latin Modern Math","Cambria Math",serif}
.step-assume{background:#fafafa}
.step-assume .hlabel{display:inline-block;font-weight:700;color:#374151;margin-right:6px}
.step-infer{background:#f8fafc;border-left:3px solid #94a3b8;padding-left:8px}
.step-infer .premises{display:inline-flex;gap:5px;flex-wrap:wrap;margin-right:6px}
.premise{background:#e2e8f0;border-radius:999px;padding:0 7px;font-size:.76rem;color:#334155}
.turnstile{color:#475569;margin-right:6px}
.step-infer .rule{float:right;color:#64748b;font-size:.76rem;margin-left:8px}
.step-compute{background:#fcfcfb}
.step-compute .just{color:#64748b;font-size:.78rem;margin-left:8px}
.step .sep{color:#6b7280;margin:0 6px}
.step .role{color:#6b7280;font-size:.76rem;margin-left:6px}
.step .math{font-family:"Latin Modern Math","Cambria Math",serif}
details.proof{border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin:12px 0;background:#fcfcfb}
details.proof summary{cursor:pointer;font-weight:600;color:var(--proof)}
.prov{font-size:.75rem;color:var(--muted);font-weight:400;margin-left:6px}
.proof-body{margin-top:8px}
.steps{width:100%;border-collapse:collapse;font-size:.86rem;margin-top:8px}
.steps th,.steps td{border-bottom:1px solid var(--line);padding:5px 6px;vertical-align:top;text-align:left}
.steps th{color:var(--muted);font-weight:600}
aside.commentary{border-left:3px solid var(--why);background:var(--why-bg);padding:8px 12px;
  margin:10px 0;font-size:.9rem;border-radius:0 8px 8px 0}
aside.commentary.kind-warning{border-color:var(--warn);background:var(--warn-bg)}
aside.commentary.kind-example{border-color:var(--ex);background:var(--ex-bg)}
aside.commentary.kind-aside{border-color:var(--aside);background:#f9fafb}
aside.commentary .tag{font-size:.72rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;
  color:var(--muted);display:block;margin-bottom:2px}
table.notation,table.dropped{width:100%;border-collapse:collapse;font-size:.9rem;margin:10px 0}
table.notation th,table.notation td,table.dropped th,table.dropped td{
  border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
.module-note{border:1px solid #fde68a;background:#fffbeb;padding:10px 14px;border-radius:8px;margin:14px 0}
footer{margin-top:60px;border-top:1px solid var(--line);padding-top:12px;color:var(--muted);font-size:.8rem}
@media(max-width:900px){
  .layout{display:block}
  nav.toc{position:static;max-height:none;border-left:none;border-top:1px solid var(--line);
    padding:12px 0 0;margin-top:24px}
}
@media print{
  body{background:#fff;font-size:11pt}
  .wrap{max-width:none;padding:0}
  nav.toc,header.top .meta{display:none}
  .layout{display:block}
  article.block{break-inside:avoid;box-shadow:none;border:1px solid #ccc}
  details.proof{break-inside:avoid}
  aside.commentary{break-inside:avoid;background:#fff;border-left:2px solid #999}
  a{color:inherit}
}
"""

JS = r"""
document.querySelectorAll('details.proof').forEach((d)=>{
  // keep proofs open by default; user can collapse
});
"""


def esc(s: str) -> str:
    parts = re.split(r"(\$[^$]*\$|\\\(.*?\\\)|\\\[.*?\\\])", s or "", flags=re.S)
    out = []
    for p in parts:
        if p.startswith("$") or p.startswith("\\(") or p.startswith("\\["):
            out.append(p)
        else:
            out.append(html.escape(p, quote=False))
    return "".join(out)


def md(s: str) -> str:
    s = esc(s)
    # Reader typography: break after Chinese sentence periods, but never
    # touch math spans (KaTeX delimiters preserved by esc()).
    parts = re.split(r"(\$\$[^$]*\$\$|\$[^$]*\$)", s)
    for i in range(0, len(parts), 2):
        parts[i] = parts[i].replace("。", "。<br>")
    s = "".join(parts)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s, flags=re.S)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return "".join(f"<p>{x.strip()}</p>" for x in re.split(r"\n\s*\n", s) if x.strip())


def formal_html(f: dict) -> str:
    if not f:
        return ""
    rows = []
    if f.get("context"):
        rows.append(("<dt>上下文</dt><dd>" + "；".join(esc(x) for x in f["context"]) + "</dd>"))
    qs = f.get("quantifiers") or []
    if qs:
        q = "，".join(esc(x) for x in qs)
        rows.append('<dt>量词前缀</dt><dd>' + q + "</dd>")
        if f.get("hypotheses") and f.get("conclusion"):
            hs = "；".join(
                esc(h.get("id", "")) + "：" + esc(h.get("text", ""))
                + (("（witness: " + esc(h["witness"]) + "）") if h.get("witness") else "")
                for h in f["hypotheses"]
            )
            rows.append("<dt>辖域</dt><dd>" + hs + " <b>→</b> " + esc(f["conclusion"]) + "</dd>")
    for h in f.get("hypotheses") or []:
        t = esc(h.get("text", ""))
        if h.get("witness"):
            t += "（witness: " + esc(h["witness"]) + "）"
        rows.append("<dt>假设 " + esc(h.get("id", "")) + "</dt><dd>" + t + "</dd>")
    if f.get("conclusion"):
        rows.append("<dt>结论</dt><dd>" + esc(f["conclusion"]) + "</dd>")
    return '<div class="formal"><div class="label">形式表述</div><dl>' + "".join(rows) + "</dl></div>"


def proof_html(p: dict) -> str:
    if not p:
        return ""
    tag = esc(p.get("provenance", ""))
    body = md(p.get("body", ""))
    steps = p.get("steps") or []
    st = ""
    if steps:
        rows = []
        for i, s in enumerate(steps, 1):
            rows.append("<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                i, esc(s.get("claim", "")), esc(",".join(s.get("from") or [])), esc(s.get("rule", ""))))
        st = ("<table class=\"steps\"><thead><tr><th>步</th><th>断言</th><th>依据</th><th>规则</th></tr></thead><tbody>"
              + "".join(rows) + "</tbody></table>")
    return ('<details class="proof" open><summary>证明<span class="prov">' + tag + '</span></summary>'
            '<div class="proof-body">' + body + st + "</div></details>")


def comment_html(c: dict) -> str:
    kind = c.get("kind", "aside")
    return ('<aside class="commentary kind-' + esc(kind) + '" id="' + esc(c.get("id", "")) + '">'
            '<span class="tag">' + esc(kind) + " · " + esc(c.get("id", "")) + "</span>"
            + md(c.get("body", "")) + "</aside>")


def rule_text(r) -> str:
    if isinstance(r, dict):
        label = r.get("label", "")
        anchor = r.get("anchor")
        return label + (f"（{anchor}）" if anchor else "")
    return str(r or "")


def math_span(f: str) -> str:
    f = f.replace("$", "")
    if "\\begin{aligned}" in f:
        return '<span class="math">\\[' + esc(f) + '\\]</span>'
    return '<span class="math">\\(' + esc(f) + '\\)</span>'


def steps_html(steps: list) -> str:
    rows = []
    for i, s in enumerate(steps, 1):
        k = s.get("kind", "note")
        sid = esc(s.get("id", f"s{i}"))
        source = esc(s.get("source", ""))
        label = {"declare": "声明", "assume": "假设", "define": "定义",
                 "claim": "命题", "infer": "推理", "compute": "计算", "note": "注"}.get(k, k)
        formula = s.get("formula")
        if formula and k == "declare":
            body = math_span(formula)
            if s.get("role"):
                body += '<span class="role">' + esc(s["role"]) + "</span>"
        elif formula and k == "assume":
            body = ('<span class="hlabel">' + esc(s.get("label", sid)) + "</span>"
                    + math_span(formula))
        elif formula and k == "define":
            body = math_span(formula)
        elif formula and k == "claim":
            body = math_span(formula)
        elif formula and k == "infer":
            ps = "".join('<span class="premise">' + esc(p) + "</span>" for p in (s.get("premises") or []))
            body = ('<span class="premises">' + ps + "</span>"
                    + '<span class="turnstile">⊢</span><span class="concl">' + math_span(formula) + "</span>"
                    + '<span class="rule">' + esc(rule_text(s.get("rule"))) + "</span>")
        elif formula and k == "compute":
            body = math_span(formula)
            if s.get("rule"):
                body += '<span class="just">' + esc(rule_text(s["rule"])) + "</span>"
        elif k == "declare":
            body = ('<span class="math">' + esc(s.get("symbol", "")) + "</span>"
                    + '<span class="sep">:</span><span>' + esc(s.get("type", "")) + "</span>"
                    + ('<span class="role">' + esc(s.get("role", "")) + "</span>" if s.get("role") else ""))
        elif k == "assume":
            body = ('<span class="hlabel">' + esc(s.get("label", s.get("id", ""))) + "</span>"
                    + esc(s.get("statement", "")))
        elif k == "define":
            body = ('<span class="math">' + esc(s.get("term", "")) + "</span>"
                    + '<span class="sep">:=</span><span>' + esc(s.get("body", "")) + "</span>")
        elif k == "claim":
            body = md(s.get("statement", "")) + (formal_html(s["formal"]) if s.get("formal") else "")
        elif k == "infer":
            ps = "".join('<span class="premise">' + esc(p) + "</span>" for p in (s.get("premises") or []))
            body = ('<span class="premises">' + ps + "</span>"
                    + '<span class="turnstile">⊢</span><span class="concl">' + esc(s.get("conclusion", "")) + "</span>"
                    + '<span class="rule">' + esc(rule_text(s.get("rule"))) + "</span>")
        elif k == "compute":
            body = ('<span class="math">' + esc(s.get("lhs", "")) + "</span>"
                    + '<span class="sep">=</span><span class="math">' + esc(s.get("rhs", "")) + "</span>"
                    + ('<span class="just">' + esc(s.get("justification", "")) + "</span>" if s.get("justification") else ""))
        else:
            body = md(s.get("body", ""))
        rows.append(f'<div class="step step-{esc(k)}" id="{sid}" data-kind="{esc(k)}" data-source="{source}">'
                    f'<span class="step-no">{i}</span><span class="step-kind">{label}</span>'
                    f'<div class="step-body">{body}</div></div>')
    return '<div class="steps">' + "".join(rows) + "</div>"



def render(base: dict, teach: dict, lecture: dict) -> str:
    bmap = {b["id"]: b for b in base.get("blocks") or []}
    cmap = {c["id"]: c for c in teach.get("comments") or []}
    sections = {s["id"]: s for s in (base.get("sections") or [])}
    subsections = {s["id"]: s for s in (base.get("spine_sections") or [])}
    kind_names = {"definition": "定义", "theorem": "定理", "proposition": "命题", "lemma": "引理",
                  "corollary": "推论", "example": "例", "counterexample": "反例", "note": "注"}
    counters = {}
    out = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width, initial-scale=1">',
           '<title>' + esc(base.get("module", "Lecture")) + '</title>',
           '<link rel="stylesheet" href="katex/katex.min.css">',
           '<style>' + CSS + '</style></head><body data-pack="' + esc(base.get("pack", "")) + '"><div class="wrap">']
    out.append('<button type="button" class="back" onclick="if (history.length > 1) history.back(); else location.href=\'/plugins/echo/beta.html\'">← 返回上一页</button>')
    out.append('<header class="top"><div><h1>' + esc(base.get("module", "")) + '</h1>'
               '<div class="meta">由 base.json + teach.json 生成的语义讲义；数学由 KaTeX 渲染。</div></div></header>')
    out.append('<div class="layout"><main>')
    current_sec = None
    current_sub = None
    for it in lecture["items"]:
        if it["kind"] == "commentary":
            c = cmap[it["ref"]]
            if c.get("target") == "@module":
                out.append('<div class="module-note">' + md(c.get("body", "")) + '</div>')
            elif not it.get("inline_of"):
                out.append(comment_html(c))
            continue
        b = bmap[it["ref"]]
        sec = b.get("section")
        sub = b.get("spine_section")
        if sec != current_sec:
            if current_sub:
                out.append("</section>")
                current_sub = None
            if current_sec:
                out.append("</section>")
            if sec:
                s = sections.get(sec, {"title": ""})
                out.append('<section class="chapter" id="sec:' + esc(sec) + '"><h2>' + esc(s.get("title", sec)) + "</h2>")
            current_sec = sec
        if sub != current_sub:
            if current_sub:
                out.append("</section>")
            if sub:
                ss = subsections.get(sub, {"title": ""})
                out.append('<section class="sub" id="sub:' + esc(sub) + '"><h3>' + esc(ss.get("title", sub)) + "</h3>")
            current_sub = sub
        kind = b.get("kind", "note")
        if kind == "table":
            kind = "note"
        ch = (sec or "0").lstrip("S")
        counters[ch] = counters.get(ch, 0) + 1
        num = f"{ch}.{counters[ch]}"
        out.append(f'<article class="block block-{esc(kind)}" id="{esc(b["id"])}" data-source="{esc(b.get("source",""))}">')
        out.append('<header><span class="badge">' + kind_names.get(kind, kind) + " " + num + "</span>"
                   + "<h4>" + esc(b.get("title", b["id"])) + '</h4>'
                   + '<a class="anchor" href="#' + esc(b["id"]) + '">#' + esc(b["id"]) + "</a></header>")
        if b.get("declarations"):
            out.append('<div class="declarations"><b>设定.</b> ' + "；".join(
                esc(d.get("symbol", "")) + "：" + esc(d.get("type", ""))
                + (f"（{esc(d.get('role',''))}）" if d.get("role") else "")
                for d in b["declarations"]) + "</div>")
        if b.get("steps"):
            out.append(steps_html(b["steps"]))
        else:
            if b.get("statement"):
                out.append('<div class="statement">' + md(b["statement"]) + "</div>")
            if b.get("formal"):
                out.append(formal_html(b["formal"]))
            if b.get("body"):
                out.append('<div class="body">' + md(b["body"]) + "</div>")
        for c in [c for c in cmap.values()
                  if c.get("target") == b["id"] and c.get("placement") == "inline"]:
            out.append(comment_html(c))
        if not b.get("steps") and b.get("proof"):
            out.append(proof_html(b["proof"]))
        if b.get("lean"):
            lean = b["lean"] if isinstance(b["lean"], dict) else {"code": str(b["lean"])}
            label = esc(lean.get("label", "Lean evidence"))
            code = lean.get("code", "")
            out.append('<details class="proof lean-evidence"><summary>' + label + '</summary>'
                       '<div class="proof-body"><pre><code>' + esc(code) + "</code></pre></div></details>")
        out.append("</article>")
    if current_sub:
        out.append("</section>")
    if current_sec:
        out.append("</section>")
    # notation / dropped appendix
    if base.get("notation"):
        out.append('<section class="chapter"><h2>记号</h2><table class="notation"><thead><tr><th>记号</th><th>含义</th></tr></thead><tbody>')
        for n in base["notation"]:
            out.append("<tr><td>" + esc(n.get("symbol", "")) + "</td><td>" + esc(n.get("meaning", "")) + "</td></tr>")
        out.append("</tbody></table></section>")
    if base.get("dropped"):
        out.append('<section class="chapter"><h2>未重建项</h2><table class="dropped"><thead><tr><th>内容</th><th>理由</th><th>源码</th></tr></thead><tbody>')
        for d in base["dropped"]:
            out.append("<tr><td>" + esc(d.get("what", "")) + "</td><td>" + esc(d.get("why", "")) + "</td><td>" + esc(d.get("source", "")) + "</td></tr>")
        out.append("</tbody></table></section>")
    out.append("</main><nav class=\"toc\"><h2>目录</h2><ul>")
    for s in base.get("sections") or []:
        out.append('<li><a href="#sec:' + esc(s["id"]) + '">' + esc(s.get("title", s["id"])) + "</a></li>")
        for ss in base.get("spine_sections") or []:
            if ss["id"].startswith(s["id"] + "."):
                out.append('<li class="sub"><a href="#sub:' + esc(ss["id"]) + '">' + esc(ss.get("title", ss["id"])) + "</a></li>")
    out.append("</ul></nav></div>")
    out.append('<footer>Generated from IR. Micro-typography: semantic HTML + KaTeX; Markdown remains a fallback view.</footer>')
    out.append('<script src="katex/katex.min.js"></script>')
    out.append('<script src="katex/contrib/auto-render.min.js"></script>')
    out.append('<script>renderMathInElement(document.body,{delimiters:[{left:"$$",right:"$$",display:true},{left:"\\\\[",right:"\\\\]",display:true},{left:"$",right:"$",display:false},{left:"\\\\(",right:"\\\\)",display:false}],throwOnError:false});</script>')
    out.append('<script src="/plugins/echo/selection-ask.js"></script>')
    out.append("</div></body></html>")
    return "\n".join(out)


def copy_assets(out_html: str | Path) -> Path:
    dest = Path(out_html).parent / "katex"
    if dest.exists():
        return dest
    shutil.copytree(KATEX_SRC, dest)
    return dest


def run(base_path: str | Path, teach_path: str | Path, out_html: str | Path) -> dict:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from . import lecture_merge
    base = json.loads(Path(base_path).read_text(encoding="utf-8"))
    teach = json.loads(Path(teach_path).read_text(encoding="utf-8"))
    lecture = lecture_merge.merge(base, teach)
    text = render(base, teach, lecture)
    Path(out_html).write_text(text, encoding="utf-8")
    assets = copy_assets(out_html)
    return {"html": str(out_html), "assets": str(assets), "blocks": len(base.get("blocks") or []),
            "comments": len(teach.get("comments") or []), "lecture": lecture}
