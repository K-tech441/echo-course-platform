"""mathlib 目录树的文件计数（章的自适应粒度用）。

章不取固定的「前 3 段」：mathlib 的目录粒度极不均匀（二层目录中位数 1 个文件、最大 225）。
做法：从模块名出发，取**最长的、文件数 ≤ max_files 的目录前缀**当章；
若 3 段目录仍超过 max_files，就继续往下切；若已经到叶子目录，就用它。
"""

from __future__ import annotations

import json
import os
from collections import defaultdict
from pathlib import Path

from . import config

CACHE = config.KNOWLEDGE / "dir-counts.json"


def build_counts(root: Path | None = None) -> dict[str, int]:
    root = root or (config.MATHLIB / "Mathlib")
    counts: dict[str, int] = defaultdict(int)
    for p in root.rglob("*.lean"):
        rel = p.relative_to(config.MATHLIB).with_suffix("")
        parts = list(rel.parts)
        for i in range(1, len(parts)):
            counts[".".join(parts[:i])] += 1
    return dict(counts)


def load_counts(rebuild: bool = False) -> dict[str, int]:
    if not rebuild and CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    data = build_counts()
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


def chapter_of(module: str, counts: dict[str, int] | None = None, max_files: int = 40) -> str:
    """最长的、文件数 ≤ max_files 的目录前缀；至少 3 段（Mathlib.X.Y）。"""
    counts = counts if counts is not None else load_counts()
    parts = module.split(".")
    if len(parts) <= 3:
        return module
    best = ".".join(parts[:3])
    for i in range(3, len(parts)):
        prefix = ".".join(parts[:i])
        n = counts.get(prefix, 0)
        if n and n <= max_files:
            best = prefix
        elif n > max_files:
            # 继续往下切，但不超过父目录
            continue
    return best
