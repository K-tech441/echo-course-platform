"""Lean-first source blocks.

优先读 `knowledge/generated/<module>.json`（由 probes/CommandDiff.lean 生成）：
- command 的 start/end/kind 来自 Lean InfoTree；
- Python 只负责给同名 block 补 name/doc_start/deriving 等展示元数据。

没有 Lean index 时才退回 `source.parse_module`，并显式标 fallback。
"""

from __future__ import annotations

import json
import os
import re

from . import config, source

# 这些 command 是 scope/元信息，不是教学 block；section/namespace 只用于上下文
DROP = {
    "moduleDoc", "section", "namespace", "end",
    "assertNotExists", "eoi", "initialize", "in",
}
KEEP = {
    "declaration", "binderPredicate", "notation", "attribute", "open", "export", "set_option",
    "universe", "variable", "macro", "syntax", "elab", "deriving",
}


def lean_commands(module: str) -> list[dict] | None:
    p = config.KNOWLEDGE / "generated" / f"{module}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    return d.get("commands") or []


def syntax_commands(module: str) -> list[dict] | None:
    p = config.KNOWLEDGE / "syntax" / f"{module}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    return d.get("commands") or []


def _syntax_blocks(module: str, cmds: list[dict], py: list[dict]) -> list[dict]:
    path = config.module_to_file(module)
    lines = path.read_text(encoding="utf-8").splitlines()
    usable = [c for c in cmds
              if isinstance(c.get("start"), int) and isinstance(c.get("stop"), int)
              and c.get("kind", "").rsplit(".", 1)[-1] not in DROP]
    out: list[dict] = []
    i = 0
    while i < len(usable):
        c = usable[i]
        s, e = c["start"], c["stop"]
        kind = c["kind"].rsplit(".", 1)[-1]
        raw = lines[s - 1].strip() if 0 < s <= len(lines) else ""
        # set_option ... in 是下一条 command 的修饰符
        if kind == "set_option" and re.match(r"^set_option\b.*\bin\s*$", raw) and i + 1 < len(usable):
            nxt = usable[i + 1]
            s, e, kind = s, nxt["stop"], nxt["kind"].rsplit(".", 1)[-1]
            i += 1
        # structure/class/inductive/def ... where 的字段 command 归并到父级
        if re.search(r"\b(?:structure|class|inductive)\b|\bwhere\s*$", raw):
            j = i + 1
            while j < len(usable) and usable[j]["kind"].rsplit(".", 1)[-1] == "binderPredicate":
                e = max(e, usable[j]["stop"])
                j += 1
            i = j
        else:
            i += 1
        p = next((b for b in py if b["start"] == s), None)
        exact = p is not None
        if p is None:
            p = next((b for b in py if s <= b["start"] <= e), None)
        out.append({
            "start": s, "end": e,
            "kind": (p or {}).get("kind") if exact else ("declaration" if kind == "declaration" else kind),
            "name": (p or {}).get("name") if exact else None,
            "qualname": (p or {}).get("qualname") if exact else None,
            "doc_start": (p or {}).get("doc_start") if exact else None,
            "docstring": (p or {}).get("docstring") if exact else None,
            "lean_kind": c.get("kind"), "lean_start": c["start"], "lean_end": e,
            "provenance": "lean_syntax",
        })
    return out


def blocks(module: str) -> tuple[list[dict], str]:
    py = source.parse_module(module).get("blocks", [])
    cmds = syntax_commands(module)
    if cmds and os.environ.get("ECHO_LEAN_SYNTAX") == "1":
        out = _syntax_blocks(module, cmds, py)
        # parse-only SyntaxIndex 目前对部分 module 会 recovery 跳过声明；
        # 只有覆盖率接近 Python block 数时才启用，否则退回 CommandDiff annotation。
        if len(out) >= max(1, int(len(py) * 0.9)):
            for i, b in enumerate(sorted(out, key=lambda x: (x["start"], x["end"])), 1):
                b["block_id"] = f"b{i:04d}-{b['start']}-{b['end']}"
            return sorted(out, key=lambda x: x["start"]), "lean_syntax"
    cmds = lean_commands(module)
    if not cmds:
        return py, "python_fallback"
    usable = [c for c in cmds
              if isinstance(c.get("start"), int) and isinstance(c.get("stop"), int)
              and c.get("kind", "").rsplit(".", 1)[-1] not in DROP]
    out = []
    for b in py:
        hits = [c for c in usable if c["start"] <= b["end"] and b["start"] <= c["stop"]]
        c = max(hits, key=lambda x: min(x["stop"], b["end"]) - max(x["start"], b["start"])) if hits else None
        x = {**b}
        if c:
            x["lean_kind"] = c.get("kind")
            x["lean_start"], x["lean_end"] = c["start"], c["stop"]
            x["lean_fresh"] = c.get("fresh") or []
            x["provenance"] = "lean"
        else:
            x["provenance"] = "unverified"
        out.append(x)
    for i, b in enumerate(sorted(out, key=lambda x: (x["start"], x["end"])), 1):
        b["block_id"] = f"b{i:04d}-{b['start']}-{b['end']}"
    return sorted(out, key=lambda x: x["start"]), "lean_annotated"
