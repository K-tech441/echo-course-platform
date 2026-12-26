"""Lean 编译检查（E5）与签名复核（E1）共用的执行器。

所有编译都在 `ECHO_LEAN_PROJECT` 里跑 `lake env lean`；结果按代码哈希缓存。
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import time
from pathlib import Path

from . import config

TMP = config.ROOT / ".echo-tmp"
CACHE = config.KNOWLEDGE / "lean-cache.json"


def _cache() -> dict:
    if CACHE.exists():
        try:
            return json.loads(CACHE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def _save_cache(c: dict) -> None:
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")


def key_of(code: str) -> str:
    return hashlib.sha256((str(config.LEAN_PROJECT) + "\n" + code).encode("utf-8")).hexdigest()[:24]


def compile_code(code: str, imports: str = "import Mathlib", use_cache: bool = True) -> dict:
    """编译一段 Lean；返回 {ok, output, cached, elapsed_s}。"""
    cache = _cache()
    k = key_of(code)
    if use_cache and k in cache:
        return {**cache[k], "cached": True}
    TMP.mkdir(exist_ok=True)
    f = TMP / f"check-{k}.lean"
    f.write_text(imports + "\n\n" + code + "\n", encoding="utf-8")
    t0 = time.time()
    # lake 在 Windows 上是 lake.exe；用 shell=False 更稳
    import shutil

    lake = shutil.which("lake")
    if not lake:
        return {"ok": False, "output": "lake not found", "cached": False, "elapsed_s": 0}
    proc = subprocess.run(
        [lake, "env", "lean", str(f)],
        cwd=str(config.LEAN_PROJECT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=900,
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    ok = proc.returncode == 0 and "error:" not in out and "uses 'sorry'" not in out
    rec = {"ok": ok, "output": out[-6000:], "elapsed_s": round(time.time() - t0, 1), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if use_cache:
        cache[k] = rec
        _save_cache(cache)
    return {**rec, "cached": False}
