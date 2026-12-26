"""Lecture audit：draft-map / range-coverage / provenance。

只做报告，不做 gate。
"""

from __future__ import annotations

import re
from pathlib import Path

from . import config

ITEM = re.compile(r"^\s*(\d+)\.\s+(.*)$")
RANGE = re.compile(r"L(\d+)\s*[–\-]\s*L?(\d+)")
HEAD = re.compile(r"^(#{1,6})\s+(\d+)(?:\.\d+)?\s*(.*)$")
MARK = re.compile(r"<!--\s*draft:\s*(\d+)\s*-->")
PROOF = re.compile(r"\*证明（([^）]+)）")
PROV = re.compile(r"（provenance:\s*([^）]+)）")
GAP = re.compile(r"缺口")
DECL = re.compile(r"^(?:(?:protected|private)\s+)?(?:noncomputable\s+)?(?:def|theorem|lemma|instance|class|structure|inductive|alias|attribute|export)\b")


def parse_draft(path: str | Path) -> list[dict]:
    out = []
    started = False
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = ITEM.match(line)
        if m:
            started = True
            n = int(m.group(1))
            body = m.group(2)
            ranges = [(int(a), int(b)) for a, b in RANGE.findall(body)]
            out.append({"id": n, "text": body, "ranges": ranges})
            continue
        if started and (line.startswith("---") or line.startswith("## ")):
            break
    return out


def parse_base(path: str | Path) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    heads = []
    for i, line in enumerate(text.splitlines(), 1):
        m = HEAD.match(line)
        if m:
            heads.append({"line": i, "level": len(m.group(1)), "number": int(m.group(2)),
                          "title": m.group(3).strip()})
    marks = [(int(n), i) for i, line in enumerate(text.splitlines(), 1)
             for n in MARK.findall(line)]
    return {"heads": heads, "marks": marks, "text": text}


def draft_map(draft: str | Path, base: str | Path) -> dict:
    items = parse_draft(draft)
    if Path(base).suffix.lower() == ".json":
        import json
        b = json.loads(Path(base).read_text(encoding="utf-8"))
        rows = []
        for it in items:
            refs = []
            for blk in b.get("blocks") or []:
                d = blk.get("draft")
                ds = d if isinstance(d, list) else ([] if d is None else [d])
                if it["id"] in ds:
                    refs.append(blk.get("id"))
            drops = []
            for x in b.get("dropped") or []:
                d = x.get("draft")
                ds = d if isinstance(d, list) else ([] if d is None else [d])
                if it["id"] in ds:
                    drops.append(x.get("what") or "?")
            rows.append({"draft": it["id"], "base_line": None,
                         "base_heading": None, "how": "base-json",
                         "blocks": refs, "dropped": drops})
        return {"draft": str(draft), "base": str(base), "items": len(items),
                "mapped": sum(1 for r in rows if r["blocks"] or r["dropped"]),
                "unmapped": [r["draft"] for r in rows if not (r["blocks"] or r["dropped"])],
                "rows": rows}
    b = parse_base(base)
    by_num = {h["number"]: h for h in b["heads"]}
    mark_by_item = {n: line for n, line in b["marks"]}
    rows = []
    for it in items:
        head = by_num.get(it["id"])
        if it["id"] in mark_by_item:
            rows.append({"draft": it["id"], "base_line": mark_by_item[it["id"]],
                         "base_heading": None, "how": "marker"})
        elif head:
            rows.append({"draft": it["id"], "base_line": head["line"],
                         "base_heading": head["title"], "how": "heading-number"})
        else:
            rows.append({"draft": it["id"], "base_line": None,
                         "base_heading": None, "how": "unmapped"})
    return {"draft": str(draft), "base": str(base), "items": len(items),
            "mapped": sum(1 for r in rows if r["base_line"]),
            "unmapped": [r["draft"] for r in rows if not r["base_line"]],
            "rows": rows}


def _source_decl_lines(module: str) -> list[int]:
    p = config.module_to_file(module)
    if p is None:
        return []
    out = []
    for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        s = re.sub(r"^@\[[^\]]*\]\s*", "", line.strip())
        if DECL.match(s):
            out.append(i)
    return out


def range_coverage(draft: str | Path, module: str) -> dict:
    items = parse_draft(draft)
    decls = _source_decl_lines(module)
    ranges = [(it["id"], a, b) for it in items for a, b in it["ranges"]]
    covered = set()
    overlaps = []
    for n, a, b in ranges:
        for x in decls:
            if a <= x <= b:
                if x in covered:
                    overlaps.append(x)
                covered.add(x)
    missing = [x for x in decls if x not in covered]
    return {"module": module, "decls": len(decls), "covered": len(covered),
            "missing": missing, "overlaps": sorted(set(overlaps)),
            "ranges": len(ranges)}


def provenance(base: str | Path) -> dict:
    text = Path(base).read_text(encoding="utf-8")
    tags = [t.strip() for t in PROOF.findall(text)]
    tags += [t.strip() for t in PROV.findall(text)]
    counts: dict[str, int] = {}
    for t in tags:
        counts[t] = counts.get(t, 0) + 1
    allowed = {"definition", "routine", "reconstructed", "mathlib", "external", "sketch"}
    bad = sorted(set(counts) - allowed)
    sketches = counts.get("sketch", 0)
    gaps = len(GAP.findall(text))
    return {"base": str(base), "proofs": len(tags), "counts": counts,
            "bad_tags": bad, "sketch": sketches, "sketch_gaps": gaps,
            "sketch_missing_gap": max(0, sketches - gaps) if sketches else 0}
