"""作者边界痕迹：把源码里的 local/local 分割信号抽成结构化 boundary。

信号不是语义判断，只是“作者在这里分了段”的证据：
- `/-!` sectioning comment
- `namespace` / `section` start/end
- primary anchor（def/class/structure/inductive）
- docstring
- 空行 gap（官方 style：空行分隔，省略空行表示成组）
- notation / attribute / set_option 块
"""

from __future__ import annotations

import json
from pathlib import Path

from . import config, source

ANCHOR = {"class", "structure", "inductive", "def", "abbrev", "irreducible_def", "axiom"}
META = {"notation", "attribute", "set_option", "open", "variable", "universe", "export", "macro", "syntax", "deriving"}


def build_boundaries(module: str) -> dict:
    d = source.parse_module(module)
    blocks = sorted(d.get("blocks", []), key=lambda b: b["start"])
    scopes = d.get("scopes", [])
    out: list[dict] = []
    prev_end = 0
    for b in blocks:
        gap = max(0, b["start"] - prev_end - 1)
        signals = []
        if b.get("kind") in ANCHOR:
            signals.append("anchor")
        if b.get("docstring"):
            signals.append("docstring")
        if gap >= 2:
            signals.append("blank_gap")
        if b.get("kind") in META:
            signals.append("meta")
        # scope start/end 可能落在 prev block 与当前 block 之间（section 行本身不是 block）
        for s in scopes:
            if prev_end < (s.get("start") or 0) <= b["start"]:
                signals.append(f"scope_start:{s.get('kind')}:{s.get('name') or ''}")
            if s.get("end") and prev_end < s["end"] <= b["start"]:
                signals.append(f"scope_end:{s.get('kind')}:{s.get('name') or ''}")
        if b.get("section") and (not out or out[-1].get("section") != b.get("section")):
            signals.append("section_comment")
        if signals:
            out.append({
                "line": b["start"], "kind": b["kind"],
                "name": b.get("qualname") or b.get("name"),
                "section": b.get("section"),
                "gap": gap, "signals": signals,
            })
        prev_end = max(prev_end, b["end"])
    return {"module": module, "boundaries": out,
            "stats": {"blocks": len(blocks), "boundaries": len(out),
                      "anchors": sum(1 for b in out if "anchor" in b["signals"]),
                      "docstrings": sum(1 for b in out if "docstring" in b["signals"]),
                      "blank_gaps": sum(1 for b in out if "blank_gap" in b["signals"])}}


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.boundaries")
    ap.add_argument("module")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    d = build_boundaries(args.module)
    if args.out:
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"written: {p}")
    print(f"{d['module']}: {d['stats']}")
    for b in d["boundaries"][:40]:
        print(f"  L{b['line']:4} {b['kind']:12} {str(b['name'])[:40]:40} gap={b['gap']} signals={b['signals']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
