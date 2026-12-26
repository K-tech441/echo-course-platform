"""调用 parse-only 签名范围探针（probes/SigRanges.lean）。

补上 `.ilean` 缺的那一半：声明名区间 → 签名区间。
之后 `.ilean` 的 usage 位置就能分 A/B（旧仓已验证的取法）。
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from . import config

TMP = config.ROOT / ".echo-tmp"
PROBE = config.PROBES / "SigRanges.lean"
MANIFEST = TMP / "sig-manifest.json"
OUT = TMP / "sig-ranges.json"


def run(modules: list[str], timeout: int = 900) -> dict:
    """modules: Mathlib 模块名；返回 {decls: [...], ...}。"""
    entries = []
    for m in modules:
        p = config.MATHLIB / (m.replace(".", "/") + ".lean")
        if p.exists():
            entries.append([m, str(p)])
    TMP.mkdir(exist_ok=True)
    MANIFEST.write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
    lake = shutil.which("lake")
    if not lake:
        raise RuntimeError("找不到 lake")
    proc = subprocess.run(
        [lake, "env", "lean", str(PROBE)],
        cwd=str(config.LEAN_PROJECT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if not OUT.exists():
        raise RuntimeError(f"探针没有产出：\n{proc.stdout[-2000:]}\n{proc.stderr[-2000:]}")
    d = json.loads(OUT.read_text(encoding="utf-8"))
    d["modules"] = [m for m, _ in entries]
    d["parse_errors"] = [
        ln.split(" ", 2)[2] for ln in proc.stdout.splitlines() if ln.startswith("# PARSE_ERR")
    ]
    return d


def index(doc: dict) -> dict[tuple[str, int, int], tuple[dict, dict]]:
    """(module, cmdLine, cmdCol) → (sigStart, sigStop)。"""
    out = {}
    for e in doc.get("decls", []):
        cs = e["cmdStart"]
        out[(e["module"], int(cs["line"]), int(cs["col"]))] = (e["sigStart"], e["sigStop"])
    return out


def load(path: Path | None = None) -> dict[tuple[str, int, int], tuple[dict, dict]]:
    p = path or OUT
    if not p.exists():
        return {}
    return index(json.loads(p.read_text(encoding="utf-8")))
