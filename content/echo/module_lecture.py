"""Module lecture artifacts：author → summary → base → teach。

这是 module-first 主路径的第 3 步。它只搭骨架、报缺口，**不设讲义硬 gate**；
质量由提示词 + 人审阅负责。
"""

from __future__ import annotations

import json
from pathlib import Path

from . import config

FILES = ("author.md", "summary.md", "spine.md", "base.md", "teach.md")
JSON_FILES = ("base.json", "teach.json")


def root(pack: str) -> Path:
    return config.pack_dir(pack) / "modules"


def module_dir(pack: str, module: str) -> Path:
    return root(pack) / module


def _template(module: str, name: str) -> str:
    if name == "author.md":
        return f"""# {module} · author

## 作者说了什么

- module doc：
- Implementation Notes：
- sectioning comments：
- 源码顺序是否匹配：

## 作者未说明

-
"""
    if name == "summary.md":
        return f"""# {module} · summary

一句话：这个 module 在做什么。

1. [定义] ...（源 Lx–Ly）
2. [陈述] ...（源 Lx–Ly）
3. [证明机制] ...（源 Lx–Ly）

重建单位：一条 = 一个重建动作
边界：
未核：
"""
    if name == "spine.md":
        return f"""# {module} · spine

一句话：这份讲义的章级结构。

## 0 导读
- 0.1 ...  [summary 1]

## 1 ...
- 1.1 ...  [summary 2,3]

分组说明：
"""
    if name == "base.md":
        return f"""# {module} · base

> 人类可读的事实材料。不要放 S1/critical/anchor/源码行号。

## 0 对象与记号

## 1 ...
"""
    return f"""---
schema: echo-teach/v1
base: base.md
---

# {module} · teach

> commentary-only；每块标对应 base 的节；不改写事实。

::: commentary id=T01 kind=why target=§1
...
:::
"""


def _json_template(module: str, name: str) -> dict:
    if name == "base.json":
        return {"schema": "echo-base/v1", "module": module, "notation": [],
                "sections": [{"id": "S1", "title": "", "draft": 1}],
                "dropped": [],
                "blocks": [{"id": "B1", "kind": "definition", "title": "",
                            "statement": "", "body": "", "source": "Lx-Ly",
                            "draft": 1, "section": "S1"}]}
    return {"schema": "echo-teach-json/v1", "base": "base.json",
            "comments": [{"id": "T1", "target": "B1", "placement": "after",
                          "kind": "why", "body": ""}]}


def init(pack: str, module: str, force: bool = False) -> dict:
    d = module_dir(pack, module)
    d.mkdir(parents=True, exist_ok=True)
    made, skipped = [], []
    for name in FILES:
        p = d / name
        if p.exists() and not force:
            skipped.append(name)
            continue
        p.write_text(_template(module, name), encoding="utf-8")
        made.append(name)
    for name in JSON_FILES:
        p = d / name
        if p.exists() and not force:
            skipped.append(name)
            continue
        p.write_text(json.dumps(_json_template(module, name), ensure_ascii=False, indent=1),
                     encoding="utf-8")
        made.append(name)
    return {"module": module, "dir": str(d), "made": made, "skipped": skipped}


def status(pack: str) -> dict:
    base = root(pack)
    mods = []
    if base.exists():
        for d in sorted(x for x in base.iterdir() if x.is_dir()):
            have = [n for n in FILES if (d / n).exists()]
            mods.append({"module": d.name, "files": have, "missing": [n for n in FILES if n not in have]})
    return {"pack": pack, "root": str(base), "modules": mods}


def check(pack: str, module: str) -> list[str]:
    """只查“有没有”，不查“写得好不好”。"""
    d = module_dir(pack, module)
    if not d.exists():
        return [f"module 目录不存在：{d}"]
    return [f"缺 {n}" for n in FILES if not (d / n).exists()]


def read(pack: str, module: str, name: str) -> str | None:
    p = module_dir(pack, module) / name
    return p.read_text(encoding="utf-8") if p.exists() else None
