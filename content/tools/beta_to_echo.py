#!/usr/bin/env python3
"""Adapter: beta pack -> Echo base/teach/lecture HTML."""
from __future__ import annotations

import json
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from echo import lecture_merge, lecture_html  # noqa: E402


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def kind_of(k: str) -> str:
    return {
        "def": "definition",
        "abbrev": "definition",
        "structure": "definition",
        "class": "definition",
        "inductive": "definition",
        "opaque": "definition",
        "theorem": "theorem",
        "lemma": "lemma",
        "instance": "theorem",
        "axiom": "theorem",
    }.get(k, "note")


def convert(pack: Path) -> dict:
    m = load(pack / "manifest.json")
    units = load(pack / "units.json").get("units", [])
    # Group by beta `section`/`section_title`; preserve source order.
    sections: OrderedDict[str, list[dict]] = OrderedDict()
    for u in units:
        title = u.get("section") or u.get("section_title") or "Module content"
        sections.setdefault(title, []).append(u)
    sec_ids = {title: f"S{i+1}" for i, title in enumerate(sections)}
    blocks = []
    for u in units:
        uid = u["id"]
        sec_title = u.get("section") or u.get("section_title") or "Module content"
        proof = {
            "provenance": "MNL from local Lean proof script",
            "body": u.get("proof_nl", ""),
        }
        blocks.append({
            "id": uid,
            "kind": kind_of(u.get("kind", "")),
            "title": u.get("title_nl") or u.get("source_name") or uid,
            "section": sec_ids[sec_title],
            "statement": u.get("statement_nl", ""),
            "proof": proof,
            "lean": {
                "label": "Lean evidence (folded)",
                "code": u.get("statement_formal", ""),
            },
            "source": f"{u.get('source_name', '')} L{u.get('line', '')}",
        })
    base = {
        "schema": "echo-base/v3",
        "module": m.get("module", ""),
        "pack": pack.name,
        "sections": [{"id": sec_ids[t], "title": t} for t in sections],
        "blocks": blocks,
    }
    teach = {
        "schema": "echo-teach/v1",
        "base": "base.json",
        "comments": [
            {
                "id": "T1",
                "target": "U001" if blocks else "@module",
                "placement": "before",
                "kind": "why",
                "body": "由 beta facts pack 转换；MNL 与证明脚本的对应关系保留在结构化证据中。",
            }
        ] if blocks else [],
    }
    return {"base": base, "teach": teach}


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("usage: beta_to_echo.py <pack>")
    pack = Path(sys.argv[1]).resolve()
    data = convert(pack)
    out = pack / "echo"
    out.mkdir(parents=True, exist_ok=True)
    base_p = out / "base.json"
    teach_p = out / "teach.json"
    lecture_p = out / "lecture.json"
    html_p = out / "lecture.html"
    base_p.write_text(json.dumps(data["base"], ensure_ascii=False, indent=2), encoding="utf-8")
    teach_p.write_text(json.dumps(data["teach"], ensure_ascii=False, indent=2), encoding="utf-8")
    lecture = lecture_merge.merge(data["base"], data["teach"])
    lecture_p.write_text(json.dumps(lecture, ensure_ascii=False, indent=2), encoding="utf-8")
    html = lecture_html.render(data["base"], data["teach"], lecture)
    html_p.write_text(html, encoding="utf-8")
    lecture_html.copy_assets(html_p)
    print(json.dumps({"pack": str(pack), "blocks": len(data["base"]["blocks"]), "html": str(html_p)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
