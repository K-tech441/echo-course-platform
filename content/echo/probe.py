"""调用 Lean 探针：生成带参数的探针文件，跑 `lake env lean`，解析 ECHO_JSON。"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import time
from pathlib import Path

from . import config

TEMPLATE = config.PROBES / "DepsProbe.lean"
TMP = config.ROOT / ".echo-tmp"


def _lake() -> str:
    exe = shutil.which("lake")
    if not exe:
        raise RuntimeError("找不到 lake：确认 elan/lake 在 PATH 上")
    return exe


def render_probe(seeds: list[str], depth: int, max_nodes: int) -> str:
    text = TEMPLATE.read_text(encoding="utf-8")
    names = ", ".join(f"`{s}" for s in seeds)
    text = re.sub(r"^def seeds : List Name := .*$", f"def seeds : List Name := [{names}]", text, count=1, flags=re.M)
    text = re.sub(r"^def depth : Nat := .*$", f"def depth : Nat := {depth}", text, count=1, flags=re.M)
    text = re.sub(r"^def maxNodes : Nat := .*$", f"def maxNodes : Nat := {max_nodes}", text, count=1, flags=re.M)
    return text


def run_probe(seeds: list[str], depth: int = 2, max_nodes: int = 400, timeout: int = 900) -> dict:
    TMP.mkdir(exist_ok=True)
    f = TMP / "DepsProbe.run.lean"
    f.write_text(render_probe(seeds, depth, max_nodes), encoding="utf-8")
    t0 = time.time()
    proc = subprocess.run(
        [_lake(), "env", "lean", str(f)],
        cwd=str(config.LEAN_PROJECT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    out = proc.stdout + "\n" + proc.stderr
    line = next((ln for ln in out.split("\n") if "ECHO_JSON:" in ln), None)
    if line is None:
        raise RuntimeError(f"探针没有输出 ECHO_JSON（exit={proc.returncode}）：\n{out[-4000:]}")
    payload = line.split("ECHO_JSON:", 1)[1].strip()
    data = json.loads(payload)
    data["elapsed_s"] = round(time.time() - t0, 1)
    data["lean_project"] = str(config.LEAN_PROJECT)
    return data
