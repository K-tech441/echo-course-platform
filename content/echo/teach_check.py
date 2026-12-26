"""teach.md schema check：只查结构/方向，不判内容质量。"""

from __future__ import annotations

import re
from pathlib import Path

HEADER = re.compile(r"^---\s*$")
BLOCK = re.compile(r"^:::\s*commentary\s+(.*)$")
ATTR = re.compile(r"(\w+)=([^\s]+)")
BASEHEAD = re.compile(r"^#{1,6}\s+(\d+)")
META = ("本文", "本层", "读法", "教学推断", "I 类", "不改事实")
KINDS = {"why", "intuition", "warning", "example", "exercise", "aside"}


def _front(text: str) -> tuple[dict, list[str]]:
    lines = text.splitlines()
    if not lines or not HEADER.match(lines[0]):
        return {}, lines
    meta = {}
    for i, line in enumerate(lines[1:], 1):
        if HEADER.match(line):
            return meta, lines[i + 1:]
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, lines


def _check_json(teach: str | Path, base: str | Path) -> dict:
    import json
    t = json.loads(Path(teach).read_text(encoding="utf-8"))
    b = json.loads(Path(base).read_text(encoding="utf-8")) if Path(base).suffix.lower() == ".json" else {}
    ids = {x.get("id") for x in (b.get("blocks") or [])}
    secs = {x.get("id") for x in (b.get("sections") or [])}
    errors, warnings = [], []
    if t.get("schema") != "echo-teach-json/v1":
        errors.append("schema 必须是 echo-teach-json/v1")
    comments = list(t.get("comments") or [])
    seen = set()
    for c in comments:
        cid = c.get("id", "?")
        if not re.fullmatch(r"T\d+", cid):
            errors.append(f"{cid}: id 必须是 T数字")
        if cid in seen:
            errors.append(f"重复 id: {cid}")
        seen.add(cid)
        if c.get("kind") not in KINDS:
            errors.append(f"{cid}: kind 非法")
        if c.get("placement") not in {"before", "after", "inline"}:
            errors.append(f"{cid}: placement 非法")
        target = c.get("target", "")
        if target not in ids and target not in secs and target != "@module":
            errors.append(f"{cid}: target 不存在：{target}")
        if not str(c.get("body") or "").strip():
            errors.append(f"{cid}: body 为空")
    return {"teach": str(teach), "base": str(base), "blocks": len(comments),
            "targets": sorted({c.get("target") for c in comments}),
            "errors": errors, "warnings": warnings, "ok": not errors}


def check(teach: str | Path, base: str | Path) -> dict:
    if Path(teach).suffix.lower() == ".json":
        return _check_json(teach, base)
    text = Path(teach).read_text(encoding="utf-8")
    meta, body = _front(text)
    base_text = Path(base).read_text(encoding="utf-8")
    targets = {int(x) for x in BASEHEAD.findall(base_text)}
    errors, warnings = [], []

    if meta.get("schema") != "echo-teach/v1":
        errors.append("缺少/错误 schema: echo-teach/v1")
    if not meta.get("base"):
        errors.append("缺少 base:")
    elif Path(meta["base"]).name != Path(base).name:
        warnings.append(f"base 字段 {meta['base']} 与传入 {Path(base).name} 不一致")

    blocks, cur, attr = [], None, {}
    for line in body:
        m = BLOCK.match(line)
        if m and cur is None:
            cur = []
            attr = dict(ATTR.findall(m.group(1)))
            continue
        if cur is not None and line.strip() == ":::":
            blocks.append({"attr": attr, "body": "\n".join(cur).strip()})
            cur = None
            continue
        if cur is not None:
            cur.append(line)
    if cur is not None:
        errors.append("存在未闭合的 ::: commentary")

    seen = set()
    counts = {}
    for i, b in enumerate(blocks, 1):
        a = b["attr"]
        for k in ("id", "kind", "target"):
            if not a.get(k):
                errors.append(f"block {i}: 缺 {k}")
        bid = a.get("id", f"#{i}")
        if bid in seen:
            errors.append(f"重复 id: {bid}")
        seen.add(bid)
        if a.get("kind") not in KINDS:
            errors.append(f"{bid}: kind 非法 {a.get('kind')!r}")
        t = a.get("target", "")
        if not re.fullmatch(r"§\d+", t):
            errors.append(f"{bid}: target 必须是 §N")
        else:
            n = int(t[1:])
            counts[n] = counts.get(n, 0) + 1
            if targets and n not in targets:
                warnings.append(f"{bid}: target {t} 在 base 中找不到节")
        if not b["body"]:
            errors.append(f"{bid}: body 为空")
        if len(b["body"]) > 600:
            warnings.append(f"{bid}: body 过长（{len(b['body'])} 字），像第二本讲义")
        for m in META:
            if m in b["body"]:
                warnings.append(f"{bid}: 出现流程话「{m}」")
    for n, c in sorted(counts.items()):
        if c > 3:
            warnings.append(f"§{n}: {c} 个 commentary 块，超过 3")

    return {"teach": str(teach), "base": str(base), "blocks": len(blocks),
            "targets": sorted(counts), "errors": errors, "warnings": warnings,
            "ok": not errors}
