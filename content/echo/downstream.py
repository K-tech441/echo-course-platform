"""全库「下游」计数（词法口径）：扫 `.ilean` 归档，数有多少宿主声明/模块提到某个名字。

口径与限制：
- 这是**词法提及**（人写在源码里的名字），不是 elaborated 依赖；对教学动机来说更接近
  「作者们用它的频率」。
- 归档覆盖 7,371/8,624 模块（85%），缺失模块会被漏计 — 报告里带 coverage。
- M1 只做「被提及的宿主数 / 模块数」；传递闭包（下游的 downstream）留 M2。
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from . import config

NAME_RE = re.compile(r'"n":"([^"]+)"')


def scan(targets: set[str]) -> dict:
    root = config.ILEAN_DIR / "Mathlib"
    files = list(root.rglob("*.ilean"))
    hosts: dict[str, set[str]] = {t: set() for t in targets}
    mods: dict[str, set[str]] = {t: set() for t in targets}
    t0 = time.time()
    scanned = 0
    for p in files:
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        scanned += 1
        mod = p.relative_to(config.ILEAN_DIR).with_suffix("").as_posix().replace("/", ".")
        refs = d.get("references") or {}
        for key, val in refs.items():
            m = NAME_RE.search(key)
            if not m:
                continue
            name = m.group(1)
            if name not in targets:
                continue
            for u in val.get("usages") or []:
                if len(u) >= 5:
                    hosts[name].add(u[4])
                    mods[name].add(mod)
    return {
        "targets": len(targets),
        "files_scanned": scanned,
        "files_total": len(files),
        "elapsed_s": round(time.time() - t0, 1),
        "hosts": {k: len(v) for k, v in hosts.items()},
        "modules": {k: len(v) for k, v in mods.items()},
        "sample_hosts": {k: sorted(v)[:5] for k, v in hosts.items() if v},
    }


def update_pack(pack: str) -> dict:
    base = config.pack_dir(pack)
    atoms_doc = json.loads((base / "atoms.json").read_text(encoding="utf-8"))
    names = {a["fqn"] for a in atoms_doc["atoms"]}
    r = scan(names)
    for a in atoms_doc["atoms"]:
        n = a["fqn"]
        a["downstream"]["lexical_hosts"] = r["hosts"].get(n, 0)
        a["downstream"]["lexical_modules"] = r["modules"].get(n, 0)
        a["downstream"]["coverage"] = round(r["files_scanned"] / max(r["files_total"], 1), 3)
        if r["sample_hosts"].get(n):
            a["downstream"]["sample"] = r["sample_hosts"][n]
    (base / "atoms.json").write_text(json.dumps(atoms_doc, ensure_ascii=False, indent=1), encoding="utf-8")
    summary = {
        "pack": pack,
        "files_scanned": r["files_scanned"],
        "files_total": r["files_total"],
        "elapsed_s": r["elapsed_s"],
        "top": sorted(
            ({"fqn": a["fqn"], "hosts": a["downstream"]["lexical_hosts"], "modules": a["downstream"]["lexical_modules"]}
             for a in atoms_doc["atoms"]),
            key=lambda x: x["hosts"], reverse=True,
        )[:15],
    }
    out = config.KNOWLEDGE / f"downstream-{pack}.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary
