"""模块级 import 解析（只读文件头，跳过 docstring / 注释里的示例）。

上一版用 `^(public )?import` 全文件扫描，把 docstring 代码块里的示例 import
（如 `Tactic/FunProp.lean` 的 ```lean import Mathlib.Analysis.Complex.Trigonometric```）
当成了真 import，造出假 hub 路径。正确做法：只扫 `module` 之后、第一个声明之前的头部。
"""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

from . import config

IMPORT_LINE = re.compile(r"^(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?(\S+)\s*$")


def module_file(module: str) -> Path | None:
    p = config.MATHLIB / (module.replace(".", "/") + ".lean")
    return p if p.exists() else None


def modules_under_prefix(prefix: str) -> list[str]:
    """枚举 Mathlib 文件系统里 prefix 下的所有 module（用于显式 all-modules）。"""
    d = config.MATHLIB / prefix.replace(".", "/")
    if not d.is_dir():
        return []
    base = config.MATHLIB
    return sorted(
        str(p.relative_to(base)).replace("\\", "/")[:-5].replace("/", ".")
        for p in d.rglob("*.lean")
    )


def _header_lines(text: str) -> list[str]:
    """取 `module` 之后、首个非 import 命令之前的行。"""
    lines = text.split("\n")
    i, n = 0, len(lines)
    # 1) 跳过版权块注释
    while i < n and not lines[i].strip():
        i += 1
    if i < n and lines[i].lstrip().startswith("/-"):
        while i < n and "-/" not in lines[i]:
            i += 1
        i += 1
    # 2) 找 module 行
    while i < n and lines[i].strip() != "module":
        i += 1
    i += 1
    # 3) 收集 import 行，遇到第一个其它命令就停
    out = []
    while i < n:
        s = lines[i].strip()
        if not s or s.startswith("--"):
            i += 1
            continue
        m = IMPORT_LINE.match(s)
        if m:
            out.append(m.group(1))
            i += 1
            continue
        break
    return out


def imports_of(module: str) -> list[str]:
    p = module_file(module)
    if p is None:
        return []
    return _header_lines(p.read_text(encoding="utf-8", errors="replace"))


def dag(modules: list[str], transitive: bool = False) -> dict[str, list[str]]:
    """模块 → 依赖模块。默认直接 import；transitive=True 时取传递闭包（与 modules 求交）。"""
    scope = set(modules)
    cache: dict[str, list[str]] = {}

    def imps(m: str) -> list[str]:
        if m not in cache:
            cache[m] = imports_of(m)
        return cache[m]

    out: dict[str, list[str]] = {}
    for m in modules:
        seen: set[str] = set()
        q = list(imps(m))
        while q:
            x = q.pop()
            if x in seen:
                continue
            seen.add(x)
            if transitive:
                q.extend(imps(x))
        out[m] = sorted(x for x in seen if x in scope and x != m)
    return out


def topo(modules: list[str], edges: dict[str, list[str]], rank: dict[str, int]) -> tuple[list[str], list[str]]:
    import heapq

    need = {m: set(edges.get(m, [])) for m in modules}
    parents = defaultdict(list)
    for m, deps in edges.items():
        for d in deps:
            parents[d].append(m)
    prio = lambda m: (-rank.get(m, 0), m)
    heap = [(prio(m), m) for m in modules if not need[m]]
    heapq.heapify(heap)
    out, done = [], set()
    while heap:
        _, m = heapq.heappop(heap)
        if m in done:
            continue
        out.append(m)
        done.add(m)
        for p in parents[m]:
            need[p].discard(m)
            if not need[p] and p not in done:
                heapq.heappush(heap, (prio(p), p))
    rest = [m for m in modules if m not in done]
    return out, rest


def module_ranks(atoms: list[dict]) -> dict[str, int]:
    r: dict[str, int] = {}
    for a in atoms:
        m = a["module"]
        r[m] = max(r.get(m, 0), a["rank"])
    return r
