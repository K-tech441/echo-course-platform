"""文档层抽取：模块文档、声明文档、docs/*.yaml 概念地图。

所有坐标都是 **1-based 行号**（与编辑器一致），哈希是规范化文本的 sha256。
这些坐标是 E2（引文可溯源）的数据源；抽取器只读源码，不改源码。
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from . import config

DOCSTRING_RE = re.compile(r"/--(?P<body>.*?)-/", re.DOTALL)
MODULE_DOC_RE = re.compile(r"/-!(?P<body>.*?)-/", re.DOTALL)
DECL_RE = re.compile(
    r"^(?P<indent>\s*)(?:@\[[^\]]*\]\s*)*"
    r"(?:protected\s+|private\s+|public\s+|noncomputable\s+|partial\s+|unsafe\s+|scoped\s+)*"
    r"(?P<kind>theorem|lemma|def|abbrev|structure|class|instance|inductive|opaque|example)\b",
    re.MULTILINE,
)


def norm(text: str) -> str:
    """规范化：统一换行、去掉行尾空白、压缩行首缩进。"""
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]
    return "\n".join(lines).strip("\n")


def hash_text(text: str) -> str:
    return "sha256:" + hashlib.sha256(norm(text).encode("utf-8")).hexdigest()[:16]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def line_of_offset(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def module_doc(path: Path) -> dict | None:
    """首个 `/-! ... -/` 块：文本、行区间、哈希、`##` 小节。"""
    text = read_text(path)
    m = MODULE_DOC_RE.search(text)
    if not m:
        return None
    body = m.group("body")
    # 行区间只覆盖**正文**，不含 `/-!` / `-/` 标记：
    # E2 的 _slice 直接按 lines 取原文，若把标记算进去，hash(text) 与 _slice 不一致。
    start = line_of_offset(text, m.start("body"))
    end = line_of_offset(text, m.end("body"))
    if body.startswith("\n"):
        start += 1
    if body.endswith("\n"):
        end -= 1
    sections: dict[str, list[int]] = {}
    cur = None
    for i, ln in enumerate(body.split("\n"), start=start):
        s = ln.strip()
        if s.startswith("## "):
            cur = s[3:].strip()
            sections[cur] = [i, i]
        elif cur:
            sections[cur][1] = i
    return {
        "text": body,
        "lines": [start, end],
        "hash": hash_text(body),
        "sections": sections,
        "file": rel_to_mathlib(path),
    }


def rel_to_mathlib(path: Path) -> str:
    try:
        return path.resolve().relative_to(config.MATHLIB.resolve()).as_posix()
    except ValueError:
        return str(path)


def decl_line(path: Path, fqn: str) -> int | None:
    """找声明所在行：源码里的名字以 fqn 结尾（处理命名空间前缀）。"""
    text = read_text(path)
    for m in DECL_RE.finditer(text):
        line = text[m.start() : text.find("\n", m.start()) if "\n" in text[m.start() :] else len(text)]
        # 取声明行里的名字（可能带命名空间前缀 / protected）
        tail = line[len(m.group(0)) :].strip()
        name = re.split(r"[\s(:{\[]", tail, maxsplit=1)[0]
        if fqn == name or fqn.endswith("." + name):
            return line_of_offset(text, m.start())
    return None


def docstring_for(path: Path, fqn: str, max_gap: int = 6) -> dict | None:
    """声明前最近的 `/-- ... -/`（中间不允许夹别的声明）。"""
    text = read_text(path)
    target = decl_line(path, fqn)
    if target is None:
        return None
    lines = text.split("\n")
    # 从声明行往上找 docstring 的结束 `-/`
    i = target - 1  # 0-based 指向声明行
    j = i - 1
    while j >= 0 and i - j <= max_gap and lines[j].strip() == "":
        j -= 1
    if j < 0 or not lines[j].strip().endswith("-/"):
        return None
    end_line = j + 1  # 1-based
    k = j
    while k >= 0 and not lines[k].lstrip().startswith("/--") and i - k <= 40:
        k -= 1
    if k < 0 or not lines[k].lstrip().startswith("/--"):
        return None
    body = "\n".join(lines[k : j + 1])
    return {
        "text": body,
        "lines": [k + 1, end_line],
        "hash": hash_text(body),
        "file": rel_to_mathlib(path),
    }


def decl_docs(module: str, fqn: str) -> dict:
    path = config.module_to_file(module)
    if path is None:
        return {"docstring": None, "module_doc": None, "file": None}
    return {
        "file": rel_to_mathlib(path),
        "docstring": docstring_for(path, fqn),
        "module_doc": module_doc(path),
    }


# ---------------------------------------------------------------- docs/*.yaml

LEAF_RE = re.compile(r"^(?P<indent>\s+)(?P<key>[^:#][^:]*?)\s*:\s*'(?P<decl>[^']+)'\s*$")


def parse_overview(path: Path) -> list[dict]:
    """area(0 缩进) → group(2) → concept(4): 'Decl'。"""
    out: list[dict] = []
    area = group = None
    for i, raw in enumerate(read_text(path).split("\n"), start=1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        m = LEAF_RE.match(raw)
        if m and indent >= 4:
            out.append(
                {"area": area, "group": group, "concept": m.group("key").strip().strip("'\""),
                 "decl": m.group("decl"), "file": path.name, "line": i}
            )
        elif raw.rstrip().endswith(":") and indent == 0:
            area = raw.strip().rstrip(":")
            group = None
        elif raw.rstrip().endswith(":") and indent == 2:
            group = raw.strip().rstrip(":")
    return out


def parse_yaml_blocks(path: Path) -> list[dict]:
    """100.yaml / 1000.yaml：`ID:` 块 + `title` / `decl` 字段。"""
    out: list[dict] = []
    cur: dict | None = None
    for i, raw in enumerate(read_text(path).split("\n"), start=1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m = re.match(r"^(\S[^:]*):\s*$", raw)
        if m:
            if cur:
                out.append(cur)
            cur = {"id": m.group(1), "title": None, "decl": None, "file": path.name, "line": i}
            continue
        if cur is None:
            continue
        t = re.match(r"^\s+title\s*:\s*(.+?)\s*$", raw)
        if t:
            cur["title"] = t.group(1).strip("'\"")
        d = re.match(r"^\s+decl\s*:\s*'?([^'\s]+)'?\s*$", raw)
        if d:
            cur["decl"] = d.group(1)
    if cur:
        out.append(cur)
    return out


def build_docs_index() -> dict:
    docs = config.MATHLIB / "docs"
    index = {
        "overview": parse_overview(docs / "overview.yaml") if (docs / "overview.yaml").exists() else [],
        "undergrad": parse_overview(docs / "undergrad.yaml") if (docs / "undergrad.yaml").exists() else [],
        "hundred": parse_yaml_blocks(docs / "100.yaml") if (docs / "100.yaml").exists() else [],
        "thousand": parse_yaml_blocks(docs / "1000.yaml") if (docs / "1000.yaml").exists() else [],
    }
    return index


def save_docs_index(index: dict, path: Path | None = None) -> Path:
    path = path or config.KNOWLEDGE / "docs-index.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_docs_index() -> dict:
    p = config.KNOWLEDGE / "docs-index.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
