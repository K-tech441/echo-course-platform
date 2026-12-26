"""AI 切分 module 的输入构建与输出校验。

- `build_brief`：把完整源码 + 作者边界 + block 表给模型；
- `validate`：检查模型 JSON 的行号覆盖、块归属、prereq 顺序；
- 规则不替模型切分，只做裁判。
"""

from __future__ import annotations

import json
from pathlib import Path

import re

from . import boundaries, config, lean_source, source as source_mod


def build_brief(module: str) -> str:
    path = config.module_to_file(module)
    if not path:
        raise FileNotFoundError(module)
    lines = path.read_text(encoding="utf-8").splitlines()
    blocks, prov = lean_source.blocks(module)
    bd = boundaries.build_boundaries(module)
    out = [f"# Segment brief · {module}", "",
           f"Source index provenance: **{prov}**", "",
           "Read the whole file. Propose segments as JSON only.", "",
           "## Author boundaries", "",
           "| line | kind | name | signals | gap |", "|---:|---|---|---|---:|"]
    for b in bd["boundaries"]:
        out.append(f"| {b['line']} | {b['kind']} | {b.get('name') or ''} | {', '.join(b['signals'])} | {b['gap']} |")
    out += ["", "## Scopes", "",
            "Author skeleton from `section` / `namespace` / `end`; use these as merge/split hints.",
            "", "| kind | name | start | end |", "|---|---|---:|---:|"]
    for s in source_mod.parse_module(module).get("scopes", []):
        out.append(f"| {s['kind']} | {s.get('name') or ''} | {s['start']} | {s.get('end') or ''} |")
    out += ["", "## Variable blocks", "",
            "| line | text |", "|---:|---|"]
    for i, ln in enumerate(lines, 1):
        if re.match(r"\s*(variable|variables)\b", ln):
            out.append(f"| {i} | {ln.strip()} |")
    out += ["", "## Blocks", "",
            "| block_id | doc_start | start | end | kind | name | provenance | lean_kind | docstring |",
            "|---|---:|---:|---:|---|---|---|---|---|"]
    for b in sorted(blocks, key=lambda x: x["start"]):
        ds = "yes" if b.get("docstring") else ""
        dstart = b.get("doc_start") or ""
        out.append(f"| {b.get('block_id')} | {dstart} | {b['start']} | {b['end']} | {b['kind']} | {b.get('qualname') or b.get('name') or ''} | {b.get('provenance')} | {b.get('lean_kind') or ''} | {ds} |")
    out += ["", "## Full source", "", "```lean"]
    for i, ln in enumerate(lines, 1):
        out.append(f"{i:4}  {ln}")
    out += ["```", ""]
    return "\n".join(out)


def _block_in(block: dict, seg: dict) -> bool:
    # 允许 segment 从 block 的 docstring 首行或命令行开始；end 必须是 block end
    return seg["start"] <= block["start"] and block["end"] <= seg["end"]


def validate(module: str, data: dict, require_lean: bool = False) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    blocks, prov = lean_source.blocks(module)
    if prov == "python_fallback":
        msg = "no Lean source index; run tools/run_command_diff.py for this module (writes knowledge/generated)"
        (errors if require_lean else warnings).append(msg)
    blocks = sorted(blocks, key=lambda x: x["start"])
    bad = [b["start"] for b in blocks if b.get("provenance") != "lean"]
    if bad:
        warnings.append(f"blocks not anchored to a Lean command: {bad[:12]}")
    segs = data.get("segments") or []
    if not isinstance(segs, list) or not segs:
        return {"ok": False, "errors": ["no segments"], "warnings": []}
    by_id = {b.get("block_id"): b for b in blocks if b.get("block_id")}
    norm = []
    for s in segs:
        x = dict(s)
        if "start_block" not in x and "end_block" not in x:
            warnings.append(f"{x.get('id')}: raw start/end used; prefer start_block/end_block")
        if "start_block" in x or "end_block" in x:
            sb = by_id.get(x.get("start_block"))
            eb = by_id.get(x.get("end_block")) if x.get("end_block") else sb
            if sb is None:
                errors.append(f"{x.get('id')}: unknown start_block {x.get('start_block')!r}")
            else:
                x["start"] = sb["start"]
            if eb is None:
                errors.append(f"{x.get('id')}: unknown end_block {x.get('end_block')!r}")
            else:
                x["end"] = eb["end"]
        norm.append(x)
    segs = norm
    if data.get("module") != module:
        errors.append(f"module field {data.get('module')!r} != {module!r}")
    ids = [s.get("id") for s in segs]
    if len(set(ids)) != len(ids):
        errors.append("duplicate segment id")
    if ids != [f"S{i}" for i in range(1, len(ids) + 1)]:
        warnings.append("segment ids are not S1..Sn in order")
    prev_end = 0
    for s in segs:
        for k in ("id", "title", "kind", "start", "end"):
            if k not in s:
                errors.append(f"{s.get('id', '?')}: missing {k}")
        if s.get("kind") not in ("concept", "api", "utility"):
            errors.append(f"{s.get('id')}: invalid kind {s.get('kind')!r}")
        if "prereqs" not in s:
            warnings.append(f"{s.get('id')}: prereqs missing (treated as empty)")
        if not isinstance(s.get("start"), int) or not isinstance(s.get("end"), int):
            errors.append(f"{s.get('id')}: start/end must be int")
            continue
        if s["start"] > s["end"]:
            errors.append(f"{s['id']}: start > end")
        if s["start"] < prev_end:
            errors.append(f"{s['id']}: source order violated (start {s['start']} < previous end {prev_end})")
        prev_end = max(prev_end, s["end"])
        inside = [b for b in blocks if _block_in(b, s)]
        if not inside:
            errors.append(f"{s['id']}: contains no source block")
            continue
        first, last = inside[0], inside[-1]
        allowed = {first["start"]}
        if first.get("doc_start"):
            allowed.add(first["doc_start"])
        if s["start"] not in allowed:
            errors.append(f"{s['id']}: start {s['start']} not at block boundary {sorted(allowed)}")
        if first.get("doc_start") and s["start"] == first["start"]:
            warnings.append(f"{s['id']}: docstring starts at {first['doc_start']} but segment starts at command line {first['start']}")
        if s["end"] != last["end"]:
            errors.append(f"{s['id']}: end {s['end']} != last block end {last['end']}")
    # exact cover, no overlap
    owners: dict[int, list[str]] = {}
    for s in segs:
        if not isinstance(s.get("start"), int) or not isinstance(s.get("end"), int):
            continue
        for b in blocks:
            if _block_in(b, s):
                owners.setdefault(b["start"], []).append(s["id"])
    for key, o in owners.items():
        if len(o) > 1:
            errors.append(f"block at {key} assigned to {', '.join(o)}")
    missing = [b["start"] for b in blocks if b["start"] not in owners]
    if missing:
        errors.append(f"uncovered blocks: {missing[:12]}")
    # prereq order / cycles
    pos = {s.get("id"): i for i, s in enumerate(segs)}
    graph: dict[str, list[str]] = {}
    for s in segs:
        sid = s.get("id")
        for p in s.get("prereqs") or []:
            if p not in pos:
                errors.append(f"{sid}: unknown prereq {p}")
            elif pos[p] >= pos[sid]:
                errors.append(f"{sid}: prereq {p} is not earlier")
            else:
                graph.setdefault(sid, []).append(p)
    # cycle check (should be impossible if all edges earlier, but keep explicit)
    color: dict[str, int] = {}

    def dfs(x: str) -> bool:
        color[x] = 1
        for y in graph.get(x, []):
            if color.get(y) == 1:
                return True
            if color.get(y, 0) == 0 and dfs(y):
                return True
        color[x] = 2
        return False

    if any(color.get(s.get("id"), 0) == 0 and dfs(s.get("id")) for s in segs if s.get("id") not in color):
        errors.append("prereq cycle")
    unique = sum(1 for o in owners.values() if len(o) == 1)
    overlaps = sum(1 for o in owners.values() if len(o) > 1)
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "stats": {"blocks": len(blocks), "segments": len(segs),
                      "assigned": unique, "overlaps": overlaps}}


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.segment")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("brief"); b.add_argument("module"); b.add_argument("--out", default=None)
    c = sub.add_parser("check"); c.add_argument("module"); c.add_argument("file")
    args = ap.parse_args(argv)
    if args.cmd == "brief":
        text = build_brief(args.module)
        if args.out:
            p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
            print(f"written: {p}")
        else:
            print(text)
        return 0
    data = json.loads(Path(args.file).read_text(encoding="utf-8"))
    r = validate(args.module, data)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
