"""源码结构索引（v2 原型）：module outline + scope + command blocks.

不替代 Lean 环境：declaration 仍然由 .ilean/probe 提供。
这一层补的是 declaration 丢掉的信息：

  - 作者目录：所有 `/-! ... -/` 块与 `#/##/###` 标题；
  - 作用域：namespace / section / variable；
  - command block：一条命令的 span、attributes、modifiers、字段；
  - 生成声明：structure/class 的投影、ctor、rec（按名字前缀标记 generated）。

解析是**行级启发式**（mathlib 风格：命令在 0 缩进，字段/证明缩进），
不是完整 Lean parser；后续可换成 Lean 前端。先用来验证模型，不直接当判据。
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, asdict, field
from pathlib import Path

from . import config

COMMENT_START = re.compile(r"/-!|/--|/-")
COMMENT_END = re.compile(r"-/")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
ATTR = re.compile(r"^\s*@\[(.*)\]\s*$")
SCOPE = re.compile(r"^\s*(namespace|section|end)\b\s*(\S+)?")
VARIABLE = re.compile(r"^\s*variable\b(.*)$")

COMMAND = re.compile(
    r"^\s*(?:(?:private|protected|public|noncomputable|partial|unsafe|scoped|meta)\s+)*"
    r"(structure|class|inductive|def|abbrev|opaque|axiom|theorem|lemma|instance|example|"
    r"irreducible_def|notation|alias|attribute|open|export|set_option|universe|initialize|macro|syntax|elab|deriving)\b"
)
NAME_AFTER = re.compile(
    r"^\s*(?:(?:private|protected|public|noncomputable|partial|unsafe|scoped|meta)\s+)*"
    r"(?:structure|class|inductive|def|abbrev|opaque|axiom|theorem|lemma|irreducible_def)\s+"
    r"([^\s({:\[\]]+)"
)
INSTANCE_NAME = re.compile(r"^\s*instance\s+([^\s:({]+)\s*:")


@dataclass
class Outline:
    kind: str          # module_doc | section_doc
    title: str
    start: int
    end: int
    headings: list[dict] = field(default_factory=list)
    text: str = ""


@dataclass
class Scope:
    kind: str          # namespace | section
    name: str
    start: int
    end: int = 0


@dataclass
class Block:
    kind: str
    name: str | None
    start: int
    end: int
    qualname: str | None = None
    attrs: list[str] = field(default_factory=list)
    modifiers: list[str] = field(default_factory=list)
    scope: list[str] = field(default_factory=list)
    variables: list[str] = field(default_factory=list)
    fields: list[str] = field(default_factory=list)
    generated: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    section: str | None = None       # 最近的 `/-!` 标题（display outline）
    scope_section: str | None = None # 最近的显式 `section Name`（variable scope）
    doc_start: int | None = None     # docstring 首行（若存在）
    to_additive: str | None = None
    deriving: list[str] = field(default_factory=list)
    docstring: str | None = None


def _comment_ranges(lines: list[str]) -> tuple[list[tuple[int, int, str]], set[int]]:
    """返回 (start,end,kind) 注释块（1-based，含端点）与注释行集合。"""
    ranges: list[tuple[int, int, str]] = []
    inside: set[int] = set()
    start = None
    kind = ""
    for i, line in enumerate(lines, 1):
        if start is None:
            m = COMMENT_START.search(line)
            if m:
                start = i
                prefix = line[m.start():m.start() + 3]
                kind = "module_doc" if prefix == "/-!" else "doc_comment" if prefix == "/--" else "comment"
                if COMMENT_END.search(line[m.end():]):
                    ranges.append((start, i, kind))
                    inside.add(i)
                    start = None
            continue
        inside.add(i)
        if COMMENT_END.search(line):
            ranges.append((start, i, kind))
            start = None
    return ranges, inside


def _outline(lines: list[str], ranges: list[tuple[int, int, str]]) -> list[Outline]:
    out = []
    for a, b, kind in ranges:
        if kind != "module_doc":
            continue
        body = []
        for i in range(a, b + 1):
            s = lines[i - 1]
            if i == a:
                p = s.find("/-!")
                if p >= 0:
                    s = s[p + 3:]
            if i == b:
                p = s.rfind("-/")
                if p >= 0:
                    s = s[:p]
            body.append((i, s))
        heads = []
        for i, s in body:
            m = HEADING.match(s.strip())
            if m:
                heads.append({"level": len(m.group(1)), "title": m.group(2).strip(), "line": i})
        title = heads[0]["title"] if heads else ""
        if not title:
            for _, s in body:
                if s.strip():
                    title = s.strip()
                    break
        text = "\n".join(s for _, s in body)
        out.append(Outline(kind="module_doc", title=title, start=a, end=b,
                           headings=heads, text=text))
    return out


def _split_inline_attr(line: str) -> tuple[list[str], str]:
    """`@[class] structure Foo` → (['class'], 'structure Foo')。"""
    m = re.match(r"^\s*@\[(.*?)\]\s*(.*)$", line)
    if m and m.group(2).strip():
        return [m.group(1).strip()], m.group(2)
    return [], line


def _top_at(line: str) -> bool:
    """这一行是否开始一条顶层命令/scope/variable/属性（含行内属性）。"""
    _, rest = _split_inline_attr(line)
    return bool(COMMAND.match(rest) or SCOPE.match(line) or VARIABLE.match(line) or ATTR.match(line))


def _strip_attrs(lines: list[str], idx: int) -> tuple[list[str], int]:
    """从 idx 向前收集紧邻的 @[...] 属性，返回 (attrs, first_attr_line_index)。"""
    attrs = []
    j = idx
    while j - 1 >= 0:
        m = ATTR.match(lines[j - 1])
        if not m:
            break
        attrs.insert(0, m.group(1).strip())
        j -= 1
    return attrs, j


def _merge_inline_modifiers(blocks: list[Block], lines: list[str]) -> list[Block]:
    """`set_option ... in` 是下一条声明的修饰符，不单独成 block。"""
    out: list[Block] = []
    i = 0
    while i < len(blocks):
        b = blocks[i]
        raw = lines[b.start - 1].strip() if 0 < b.start <= len(lines) else ""
        if (b.kind == "set_option" and re.match(r"^set_option\b.*\bin\s*$", raw)
                and i + 1 < len(blocks)):
            nxt = blocks[i + 1]
            nxt.start = b.start
            if b.doc_start and not nxt.doc_start:
                nxt.doc_start = b.doc_start
            nxt.modifiers = list(dict.fromkeys(b.modifiers + nxt.modifiers + ["set_option"]))
            i += 2
            out.append(nxt)
            continue
        out.append(b)
        i += 1
    return out


def _command_end(lines: list[str], start: int, in_comment: set[int]) -> int:
    """下一条顶层命令/scope/variable/属性 或 EOF；字段与证明缩进，不会截断。"""
    j = start
    while j < len(lines):
        ln = lines[j]
        if j + 1 in in_comment or not ln.strip():
            j += 1
            continue
        if j > start and _top_at(ln):
            break
        j += 1
    return j  # 1-based exclusive-ish (line index j+1 is next); caller stores j as end line


def parse_module(module: str) -> dict:
    path = config.module_to_file(module)
    if path is None:
        raise FileNotFoundError(f"module 源文件不存在：{module}")
    lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
    ranges, comments = _comment_ranges(lines)
    outlines = _outline(lines, ranges)

    scopes: list[Scope] = []
    stack: list[Scope] = []
    variables: list[str] = []
    blocks: list[Block] = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if i + 1 in comments or not ln.strip():
            i += 1
            continue
        sm = SCOPE.match(ln)
        if sm:
            kind, name = sm.group(1), (sm.group(2) or "")
            if kind in ("namespace", "section"):
                s = Scope(kind=kind, name=name, start=i + 1)
                scopes.append(s)
                stack.append(s)
            else:  # end
                if stack:
                    stack.pop().end = i + 1
            i += 1
            continue
        vm = VARIABLE.match(ln)
        if vm:
            variables.append(vm.group(1).strip())
            i += 1
            continue
        inline_attrs, rest = _split_inline_attr(ln)
        cm = COMMAND.match(rest)
        if not cm:
            i += 1
            continue
        attrs, attr_start = _strip_attrs(lines, i)
        attrs = inline_attrs + attrs
        start = attr_start + 1  # 1-based
        end = _command_end(lines, i, comments)
        raw = "\n".join(lines[i:end])
        kind = cm.group(1)
        name = None
        nm = NAME_AFTER.match(rest)
        if nm:
            name = nm.group(1)
        elif kind == "instance":
            im = INSTANCE_NAME.match(rest)
            name = im.group(1) if im else None
        fields = []
        if kind in ("structure", "class"):
            for line in lines[i:end]:
                fm = re.match(r"^\s{2,}([A-Za-z_][\w']*)\s*:", line)
                if fm:
                    fields.append(fm.group(1))
        generated = []
        if name and kind in ("structure", "class"):
            generated = [f"{name}.mk", f"{name}.rec"] + [f"{name}.{f}" for f in fields]
        flags = []
        joined_attrs = " ".join(attrs)
        for f in ("to_additive", "simps", "deprecated", "instance_reducible", "expose"):
            if f in joined_attrs:
                flags.append(f)
        if kind == "deriving" or "deriving" in raw:
            flags.append("deriving")
        # docstring: 紧邻的 /-- ... -/ 注释（属于命令，不是 outline）
        docstring = None
        doc_start = None
        for a, b, ck in ranges:
            if ck in ("comment", "doc_comment") and b == start - 1:
                docstring = "\n".join(lines[a - 1:b])
                doc_start = a
                break
        ns_names = [s.name for s in stack if s.kind == "namespace" and s.name]
        sec = None
        for o in outlines:
            if o.start <= start and o.title:
                sec = o.title
            if start <= o.end:
                for h in o.headings:
                    if h["line"] <= start and h["title"]:
                        sec = h["title"]
        scope_section = None
        for s in stack:
            if s.kind == "section" and s.name:
                scope_section = s.name
        to_add = None
        m_add = re.search(r"to_additive(?:\s*\([^)]*\))?\s+([A-Za-z_][\w.]*)", joined_attrs)
        if m_add:
            to_add = m_add.group(1)
            generated.append(to_add)
        deriv = []
        for line in lines[i:end]:
            m_d = re.match(r"^\s*deriving\s+(.+)$", line)
            if m_d:
                deriv = [x.strip() for x in m_d.group(1).split(",") if x.strip()]
        blocks.append(Block(
            kind=kind, name=name, start=start, end=end,
            qualname=(".".join(ns_names + [name]) if name else None),
            attrs=attrs, section=sec, scope_section=scope_section, doc_start=doc_start,
            to_additive=to_add, deriving=deriv,
            modifiers=[m.group(0).strip() for m in re.finditer(
                r"\b(?:private|protected|public|noncomputable|partial|unsafe|scoped)\b", ln)],
            scope=[s.name for s in stack if s.name],
            variables=list(variables), fields=fields, generated=generated,
            flags=flags, docstring=docstring,
        ))
        i = end

    blocks = _merge_inline_modifiers(blocks, lines)

    return {
        "module": module,
        "file": str(path.relative_to(config.MATHLIB)).replace("\\", "/"),
        "outline": [asdict(x) for x in outlines],
        "scopes": [asdict(x) for x in scopes],
        "blocks": [asdict(x) for x in blocks],
    }


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.source")
    ap.add_argument("module")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    data = parse_module(args.module)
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
