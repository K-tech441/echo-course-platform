"""Render lecture IR to XeLaTeX / PDF.

Markdown is a fallback view; this is the print/semantic target.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

PREAMBLE = r"""\documentclass[UTF8,11pt]{ctexart}
\usepackage[a4paper,left=2.2cm,right=5.4cm,top=2.4cm,bottom=2.4cm,marginparwidth=4.6cm,marginparsep=0.35cm]{geometry}
\usepackage{amsmath,amssymb,amsthm,mathtools}
\usepackage{booktabs,longtable,array}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}
\setmainfont{DejaVuSerif}[Path=D:/texlive/2026/texmf-dist/fonts/truetype/public/dejavu/,Extension=.ttf]
\setlength{\parindent}{2em}
\setlength{\parskip}{0.45em}
\renewcommand{\proofname}{证明}
\theoremstyle{definition}
\newtheorem{definition}{定义}[section]
\newtheorem{theorem}{定理}[section]
\newtheorem{proposition}{命题}[section]
\newtheorem{lemma}{引理}[section]
\newtheorem{corollary}{推论}[section]
\newtheorem{example}{例}[section]
\newtheorem{counterexample}{反例}[section]
\newtheorem{note}{注}[section]
\theoremstyle{remark}
\newtheorem*{remark}{说明}
\newcommand{\formal}[1]{\par\smallskip\noindent\textbf{形式表述.}\par\smallskip#1}
\newcommand{\prov}[1]{\textnormal{（#1）}}
"""


def escape_text(s: str) -> str:
    """Escape non-math text; preserve $...$, \(...\), \[...\]."""
    s = s.replace("⨆", r"\(\bigsqcup\)").replace("⨅", r"\(\bigwedge\)")
    parts = re.split(r"(\$[^$]*\$|\\\(.*?\\\)|\\\[.*?\\\])", s, flags=re.S)
    out = []
    for p in parts:
        if p.startswith("$") or p.startswith("\\(") or p.startswith("\\["):
            out.append(p)
            continue
        p = p.replace("\\", r"\textbackslash{}")
        for a, b in [("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"),
                     ("{", r"\{"), ("}", r"\}"), ("^", r"\^{}"), ("~", r"\textasciitilde{}"),
                     ("<", r"\textless{}"), (">", r"\textgreater{}")]:
            p = p.replace(a, b)
        out.append(p)
    return "".join(out)


def paragraphs(s: str) -> str:
    s = s.strip()
    if not s:
        return ""
    s = escape_text(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s, flags=re.S)
    s = re.sub(r"`([^`]+)`", r"\\texttt{\1}", s)
    return "\n\n".join(x.strip() for x in re.split(r"\n\s*\n", s) if x.strip())


def formal_block(f: dict) -> str:
    if not f:
        return ""
    items = []
    ctx = f.get("context") or []
    if ctx:
        items.append(r"\item[上下文] " + "；".join(escape_text(x) for x in ctx))
    qs = f.get("quantifiers") or []
    if qs:
        qtxt = r"，".join(escape_text(x) for x in qs)
        items.append(r"\item[量词前缀] " + qtxt)
        if f.get("hypotheses") and f.get("conclusion"):
            hs = "；".join(
                escape_text(h.get("id", "")) + "：" + escape_text(h.get("text", ""))
                + (("（witness: " + escape_text(h["witness"]) + "）") if h.get("witness") else "")
                for h in f["hypotheses"]
            )
            items.append(r"\item[辖域] " + hs + r" \(\to\) " + escape_text(f["conclusion"]))
    for h in f.get("hypotheses") or []:
        t = escape_text(h.get("text", ""))
        if h.get("witness"):
            t += r"（witness: " + escape_text(h["witness"]) + "）"
        items.append(r"\item[假设 " + escape_text(h.get("id", "")) + "] " + t)
    if f.get("conclusion"):
        items.append(r"\item[结论] " + escape_text(f["conclusion"]))
    if not items:
        return ""
    return ("\\par\\smallskip\\noindent\\textbf{形式表述.}\\par\\smallskip"
            "\\begin{description}\n"
            + "\n".join(items) + "\n\\end{description}")


def proof_block(p: dict) -> str:
    if not p:
        return ""
    tag = p.get("provenance", "")
    body = paragraphs(p.get("body", ""))
    steps = p.get("steps") or []
    step_tex = ""
    if steps:
        rows = []
        for i, s in enumerate(steps, 1):
            rows.append(f"{i} & {escape_text(s.get('claim',''))} & {escape_text(','.join(s.get('from') or []))} & {escape_text(s.get('rule',''))} \\\\")
        step_tex = (
            "\n\\begin{center}\\small\n\\begin{tabular}{r p{0.38\\linewidth} p{0.16\\linewidth} p{0.22\\linewidth}}\n"
            "\\toprule 步 & 断言 & 依据 & 规则 \\\\ \\midrule\n"
            + "\n".join(rows)
            + "\n\\bottomrule\\end{tabular}\\end{center}\n"
        )
    return "\\begin{proof}[" + escape_text(tag) + "]\n" + body + step_tex + "\n\\end{proof}"


def rule_text_tex(r) -> str:
    if isinstance(r, dict):
        label = r.get("label", "")
        anchor = r.get("anchor")
        return escape_text(label) + (f"（{escape_text(anchor)}）" if anchor else "")
    return escape_text(str(r or ""))


def math_tex(f: str) -> str:
    return "$" + f.replace("$", "") + "$"


def formula_tex(f: str) -> str:
    if "\\begin{aligned}" in f:
        return "\\par\\smallskip\\[" + f + "\\]\\par\\smallskip"
    return math_tex(f)


def steps_tex(steps: list) -> str:
    rows = []
    for s in steps:
        k = s.get("kind", "note")
        sid = escape_text(s.get("id", ""))
        formula = s.get("formula")
        if formula and k == "declare":
            body = formula_tex(formula)
            if s.get("role"):
                body += "（" + escape_text(s["role"]) + "）"
            body += " \\hfill {\\scriptsize " + sid + "}"
        elif formula and k == "assume":
            body = "[" + escape_text(s.get("label", sid)) + "] " + math_tex(formula)
        elif formula and k == "define":
            body = formula_tex(formula)
        elif formula and k == "claim":
            body = formula_tex(formula)
        elif formula and k == "infer":
            ps = ", ".join(escape_text(p) for p in (s.get("premises") or []))
            body = "$" + ps + " \\;\\vdash\\; " + formula.replace("$", "") + "$"
            body += " \\hfill {\\scriptsize " + rule_text_tex(s.get("rule")) + "}"
        elif formula and k == "compute":
            body = formula_tex(formula)
            if s.get("rule"):
                body += " \\hfill {\\scriptsize " + rule_text_tex(s["rule"]) + "}"
        elif k == "declare":
            body = escape_text(s.get("symbol", "")) + " : " + escape_text(s.get("type", ""))
            if s.get("role"):
                body += "（" + escape_text(s["role"]) + "）"
            body += " \\hfill {\\scriptsize " + sid + "}"
        elif k == "assume":
            body = "[" + escape_text(s.get("label", sid)) + "] " + escape_text(s.get("statement", ""))
        elif k == "define":
            body = escape_text(s.get("term", "")) + " := " + escape_text(s.get("body", ""))
        elif k == "claim":
            body = escape_text(s.get("statement", ""))
            if s.get("formal"):
                body += "\\par\\smallskip" + formal_block(s["formal"])
        elif k == "infer":
            raw = s.get("conclusion", "")
            ps = ", ".join(escape_text(p).replace("$", "") for p in (s.get("premises") or []))
            if re.search(r"[\u4e00-\u9fff，。；：、（）]|\\\(|\\\[|\\textless", raw):
                body = escape_text(ps) + " $\\vdash$ " + escape_text(raw)
            else:
                concl = escape_text(raw).replace("$", "")
                body = "$" + ps + " \\;\\vdash\\; " + concl + "$"
            body += " \\hfill {\\scriptsize " + rule_text_tex(s.get("rule")) + "}"
        elif k == "compute":
            body = escape_text(s.get("lhs", "")) + " = " + escape_text(s.get("rhs", ""))
            if s.get("justification"):
                body += " \\hfill {\\scriptsize " + escape_text(s["justification"]) + "}"
        else:
            body = paragraphs(s.get("body", ""))
        rows.append("\\item[" + escape_text(k) + "] " + body)
    return "\\begin{description}\n" + "\n".join(rows) + "\n\\end{description}"



def commentary(c: dict) -> str:
    body = paragraphs(c.get("body", ""))
    color = {"why": "blue", "intuition": "teal", "warning": "red",
             "example": "purple", "exercise": "orange", "aside": "gray"}.get(c.get("kind"), "black")
    return ("\\marginpar{\\raggedright\\footnotesize\\textcolor{" + color + "}{\\textbf{"
            + escape_text(c.get("kind", "")) + " " + escape_text(c.get("id", "")) + ".} "
            + body + "}}")


def render(base: dict, teach: dict, lecture: dict) -> str:
    bmap = {b["id"]: b for b in base.get("blocks") or []}
    cmap = {c["id"]: c for c in teach.get("comments") or []}
    sections = {s["id"]: s for s in (base.get("sections") or [])}
    subsections = {s["id"]: s for s in (base.get("spine_sections") or [])}
    out = [PREAMBLE, "\\begin{document}", "\\tableofcontents", "\\newpage"]
    current_sec = current_sub = None
    for it in lecture["items"]:
        if it["kind"] == "commentary":
            c = cmap[it["ref"]]
            if c.get("target") == "@module":
                out += ["\\begin{quote}\\small " + paragraphs(c.get("body", "")) + "\\end{quote}"]
            elif not it.get("inline_of"):
                out += [commentary(c)]
            continue
        b = bmap[it["ref"]]
        sec = b.get("section")
        if sec and sec != current_sec:
            s = sections.get(sec, {"id": sec, "title": ""})
            out += [f"\\section{{{escape_text(s.get('title',''))}}}\\label{{sec:{sec}}}"]
            current_sec, current_sub = sec, None
        sub = b.get("spine_section")
        if sub and sub != current_sub:
            ss = subsections.get(sub, {"id": sub, "title": ""})
            out += [f"\\subsection{{{escape_text(ss.get('title',''))}}}\\label{{sub:{sub}}}"]
            current_sub = sub
        kind = b.get("kind", "note")
        if kind == "table":
            kind = "note"
        title = escape_text(b.get("title") or b.get("id"))
        out += [f"\\begin{{{kind}}}[{escape_text(b['id'])} · {title}]\\label{{{b['id']}}}"]
        if b.get("declarations"):
            decs = "；".join(escape_text(d.get("symbol", "")) + "：" + escape_text(d.get("type", ""))
                            + (f"（{escape_text(d.get('role',''))}）" if d.get("role") else "")
                            for d in b["declarations"])
            out += ["\\noindent\\textbf{设定.} " + decs + "\\par"]
        if b.get("steps"):
            out += [steps_tex(b["steps"])]
        else:
            if b.get("statement"):
                out += [paragraphs(b["statement"])]
            if b.get("formal"):
                out += [formal_block(b["formal"])]
            if b.get("body"):
                out += [paragraphs(b["body"])]
        for c in [c for c in cmap.values()
                  if c.get("target") == b["id"] and c.get("placement") == "inline"]:
            out += [commentary(c)]
        if not b.get("steps") and b.get("proof"):
            out += [proof_block(b["proof"])]
        out += [f"\\end{{{kind}}}"]
    if base.get("notation"):
        out += ["\\section*{记号}", "\\begin{longtable}{@{}p{0.22\\linewidth}p{0.72\\linewidth}@{}}", "\\toprule 记号 & 含义 \\\\ \\midrule"]
        for n in base["notation"]:
            out += [escape_text(n.get("symbol", "")) + " & " + escape_text(n.get("meaning", "")) + " \\\\"]
        out += ["\\bottomrule\\end{longtable}"]
    if base.get("dropped"):
        out += ["\\section*{未重建项}", "\\begin{longtable}{@{}p{0.26\\linewidth}p{0.46\\linewidth}p{0.18\\linewidth}@{}}", "\\toprule 内容 & 理由 & 源码 \\\\ \\midrule"]
        for d in base["dropped"]:
            out += [escape_text(d.get("what", "")) + " & " + escape_text(d.get("why", "")) + " & " + escape_text(d.get("source", "")) + " \\\\"]
        out += ["\\bottomrule\\end{longtable}"]
    out += ["\\end{document}"]
    return "\n\n".join(out)


def run(base_path: str | Path, teach_path: str | Path, out_tex: str | Path,
        compile_pdf: bool = True, xelatex: str | None = None) -> dict:
    import json
    base = json.loads(Path(base_path).read_text(encoding="utf-8"))
    teach = json.loads(Path(teach_path).read_text(encoding="utf-8"))
    # 复用 merge，保持 lecture.json 一致
    from . import lecture_merge
    lecture = lecture_merge.merge(base, teach)
    tex = render(base, teach, lecture)
    Path(out_tex).write_text(tex, encoding="utf-8")
    pdf = Path(out_tex).with_suffix(".pdf")
    status = "tex-only"
    if compile_pdf:
        exe = xelatex or shutil.which("xelatex") or r"D:\texlive\2026\bin\windows\xelatex.exe"
        if not Path(exe).exists() and not shutil.which(exe):
            return {"tex": str(out_tex), "pdf": None, "status": "xelatex-missing"}
        for _ in range(2):
            r = subprocess.run([exe, "-interaction=nonstopmode", "-halt-on-error", str(Path(out_tex).name)],
                               cwd=str(Path(out_tex).parent), capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
            if r.returncode != 0:
                return {"tex": str(out_tex), "pdf": None, "status": "latex-error",
                        "log": (r.stdout or "")[-4000:] + (r.stderr or "")[-1000:]}
        status = "ok"
    return {"tex": str(out_tex), "pdf": str(pdf) if pdf.exists() else None,
            "status": status, "lecture": lecture}

