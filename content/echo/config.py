"""Echo 的路径与环境配置。"""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATHLIB = Path(os.environ.get("ECHO_MATHLIB", r"D:\lean\munkres_lean\.lake\packages\mathlib"))
LEAN_PROJECT = Path(os.environ.get("ECHO_LEAN_PROJECT", r"D:\lean\munkres_lean"))
ILEAN_DIR = Path(os.environ.get("ECHO_ILEAN_DIR", r"D:\lean\mathlib-ilean-archive"))
KNOWLEDGE = ROOT / "knowledge"
PACKS = ROOT / "packs"
PROBES = ROOT / "probes"


def module_to_file(module: str) -> Path | None:
    """Mathlib 模块名 → 源文件路径；找不到返回 None。"""
    if not module:
        return None
    rel = module.replace(".", os.sep) + ".lean"
    p = MATHLIB / rel
    return p if p.exists() else None


def pack_dir(pack: str | None = None) -> Path:
    name = pack or os.environ.get("ECHO_PACK", "spike")
    return PACKS / name
