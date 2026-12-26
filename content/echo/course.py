"""Course intake：用户要学什么、有什么基础、参考书范围、目标深度。

这是 module-first 主路径的第 1 步。它不选具体声明，只产出：
- area prefix
- module 集合（可来自 branch.json）
- learner profile（known/frontier）
- reference scope（书名/章节范围）
"""

from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path

from . import branch_spec, config

SCHEMA = "course-v1"


def path(pack: str) -> Path:
    return config.pack_dir(pack) / "course.json"


def default(pack: str) -> dict:
    """从 branch 推断一个最小 course；没有 branch 时返回空壳。"""
    try:
        b = branch_spec.load(pack)
    except Exception:
        b = {"modules": [], "known": [], "frontier": [], "source": {}}
    return {
        "schema_version": SCHEMA,
        "pack": pack,
        "goal": {
            "topic": "",
            "outcome": "",
            "depth": "read-proofs",
        },
        "background": [],
        "reference": {"title": "", "range": ""},
        "area": {"prefix": "", "modules": list(b.get("modules") or [])},
        "learner": {
            "known": list(b.get("known") or []),
            "frontier": list(b.get("frontier") or []),
        },
        "notes": "",
        "created_at": _dt.datetime.now().isoformat(timespec="seconds"),
    }


def load(pack: str) -> dict:
    p = path(pack)
    if not p.exists():
        return default(pack)
    d = json.loads(p.read_text(encoding="utf-8"))
    d.setdefault("schema_version", SCHEMA)
    d.setdefault("pack", pack)
    return d


def save(pack: str, d: dict) -> Path:
    p = path(pack)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def validate(d: dict) -> list[str]:
    errs: list[str] = []
    if d.get("schema_version") != SCHEMA:
        errs.append(f"schema_version 必须是 {SCHEMA}")
    goal = d.get("goal") or {}
    if not str(goal.get("topic") or "").strip():
        errs.append("goal.topic 为空")
    if not str(goal.get("depth") or "").strip():
        errs.append("goal.depth 为空")
    area = d.get("area") or {}
    if not list(area.get("modules") or []):
        errs.append("area.modules 为空")
    ref = d.get("reference") or {}
    if not str(ref.get("title") or "").strip():
        errs.append("reference.title 为空")
    return errs


def merge_branch(pack: str, d: dict) -> dict:
    """把 branch 的 module/known/frontier 合并进 course，不覆盖用户已填内容。"""
    b = branch_spec.load(pack)
    area = d.setdefault("area", {})
    if not area.get("modules"):
        area["modules"] = list(b.get("modules") or [])
    learner = d.setdefault("learner", {})
    if not learner.get("known"):
        learner["known"] = list(b.get("known") or [])
    if not learner.get("frontier"):
        learner["frontier"] = list(b.get("frontier") or [])
    return d
