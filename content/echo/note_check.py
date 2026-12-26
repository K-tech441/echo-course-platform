"""Validate a Segment Note against `prompts/lecture-protocol.md` (v0.1)."""

from __future__ import annotations

import json
import re
from pathlib import Path

REQUIRED = ("protocol", "segment", "context", "thesis", "narrative", "delta", "claims",
            "construction", "examples", "ambiguities", "checkpoint", "takeaway", "anchors")
LEAN_WORDS = re.compile(r"\b(structure|field|instance|projection|Prop|Type\*|#check|#eval|def)\b")


def _s(v) -> str:
    return v.strip() if isinstance(v, str) else ""


def check(note: dict) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    for k in REQUIRED:
        if k not in note:
            errors.append(f"missing {k}")
    if not str(note.get("protocol", "")).startswith("echo-note/"):
        errors.append("protocol 必须是 echo-note/*")
    seg = note.get("segment") or {}
    for k in ("id", "module", "title", "role"):
        if not _s(seg.get(k)):
            errors.append(f"segment.{k} 为空")
    if seg.get("role") not in {"core", "local", "api", "support", "bridge"}:
        errors.append(f"segment.role 非法：{seg.get('role')!r}")
    if not _s(note.get("thesis")):
        errors.append("thesis 为空")
    nar = note.get("narrative") or {}
    if nar.get("mode") not in {"source", "deductive", "insight", "hybrid"}:
        errors.append(f"narrative.mode 非法：{nar.get('mode')!r}")
    if not _s(nar.get("why")):
        errors.append("narrative.why 为空")

    ctx = note.get("context") or {}
    if not isinstance(ctx.get("variables"), list) or not ctx["variables"]:
        errors.append("context.variables 必须是非空数组")
    if not isinstance(ctx.get("assumptions", []), list):
        errors.append("context.assumptions 必须是数组")
    if not isinstance(ctx.get("notation", []), list):
        errors.append("context.notation 必须是数组")

    claims = note.get("claims") or []
    if not claims:
        errors.append("claims 不能为空")
    ids = set()
    for c in claims:
        cid = _s(c.get("id"))
        if not cid or cid in ids:
            errors.append(f"claim id 缺失/重复：{cid!r}")
        ids.add(cid)
        if c.get("kind") not in {"D", "M", "P", "I", "E"}:
            errors.append(f"{cid}: kind 非法")
        if not _s(c.get("prose")):
            errors.append(f"{cid}: prose 为空")
        f = c.get("formal")
        if c.get("kind") in {"D", "M", "P"}:
            if not isinstance(f, dict) or not _s(f.get("judgment")):
                errors.append(f"{cid}: fact claim 缺 formal.judgment")
            elif f.get("base") != "CIC":
                errors.append(f"{cid}: formal.base 应为 CIC")
        if not _s(c.get("source")):
            warnings.append(f"{cid}: 缺 source")
        if _s(c.get("prose")) and LEAN_WORDS.search(c["prose"]):
            warnings.append(f"{cid}: prose 出现 Lean 术语，检查是否应移入 anchor")

    for i, s in enumerate(note.get("construction") or []):
        if not _s(s.get("claim")):
            errors.append(f"construction[{i}].claim 为空")
        if not _s(s.get("justification")):
            errors.append(f"construction[{i}].justification 为空")

    ex = note.get("examples") or []
    if not any(e.get("kind") == "example" for e in ex):
        errors.append("至少一个 example")
    for i, e in enumerate(ex):
        if e.get("kind") not in {"example", "non_example"}:
            errors.append(f"examples[{i}].kind 非法")
        if not _s(e.get("what")):
            errors.append(f"examples[{i}].what 为空")

    cp = note.get("checkpoint") or {}
    if not _s(cp.get("prompt")) or not _s(cp.get("answer")):
        errors.append("checkpoint 缺 prompt/answer")
    if cp.get("checker") not in {"lean", "exact", "rubric"}:
        errors.append("checkpoint.checker 非法")
    if not _s(note.get("takeaway")):
        errors.append("takeaway 为空")
    if not isinstance(note.get("anchors"), list):
        errors.append("anchors 必须是数组")

    return {"ok": not errors, "errors": errors, "warnings": warnings}


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="echo.note-check")
    ap.add_argument("file")
    args = ap.parse_args(argv)
    note = json.loads(Path(args.file).read_text(encoding="utf-8"))
    r = check(note)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
