"""Migrate echo-base/v1 coarse blocks to v2 steps."""

from __future__ import annotations

import json
import re
from pathlib import Path

from .latexize import latexize, _math


def _norm(s: str) -> str:
    return (s or "").replace("$", "").strip()


def _mathsym(s: str) -> str:
    s = (s or "").strip().strip("$").strip()
    if not s:
        return s
    if "$" in s:
        return s
    if re.fullmatch(r"[A-Za-z]|[\u03b1-\u03c9\u0391-\u03a9]|ℕ|ℝ|ℤ|ℚ|ℂ", s) or "_" in s or "^" in s:
        return "$" + _math(s) + "$"
    return s


def _split_syms(s: str) -> list[str]:
    parts = [x.strip() for x in re.split(r"[,，、]", s or "") if x.strip()]
    if len(parts) > 1 and all(re.fullmatch(r"[A-Za-z\u03b1-\u03c9\u0391-\u03a9]+", p) for p in parts):
        return parts
    return [s.strip()] if (s or "").strip() else []


def _split_sentences(s: str) -> list[str]:
    s = (s or "").strip()
    if not s:
        return []
    parts = re.split(r"(?<=[。；])", s)
    return [p.strip() for p in parts if p.strip()]


def migrate_block(b: dict) -> dict:
    if b.get("steps"):
        return b
    steps = []
    declared = set()

    def add(kind, **kw):
        n = len(steps) + 1
        steps.append({"id": f"{b['id']}.{n}", "kind": kind, **kw})

    for d in b.get("declarations") or []:
        for sym in _split_syms(d.get("symbol", "")):
            add("declare", symbol=_mathsym(sym), type=latexize(d.get("type", "")),
                role=d.get("role", "fixed"), source=b.get("source", ""))
            declared.add(_norm(sym))
    f = b.get("formal") or {}
    for c in f.get("context") or []:
        if not c:
            continue
        sym, typ = (c.split(":", 1) + [""])[:2] if ":" in c else (c, "")
        sym = sym.strip()
        if _norm(sym) in declared:
            continue
        typ = typ.strip().strip("$").strip()
        if typ and "$" not in typ and "\\" in typ:
            typ = "$" + typ + "$"
        add("declare", symbol=_mathsym(sym), type=latexize(typ),
            role="fixed", source=b.get("source", ""))
        declared.add(_norm(sym))
    for h in f.get("hypotheses") or []:
        add("assume", label=h.get("id", f"h{len(steps)+1}"),
            statement=h.get("text", ""), source=b.get("source", ""))
    claim_formal = {k: v for k, v in f.items() if k in ("context", "quantifiers", "conclusion")}
    if b.get("statement"):
        add("claim", statement=b["statement"],
            **({"formal": claim_formal} if claim_formal else {}),
            source=b.get("source", ""))
    elif f.get("conclusion"):
        add("claim", statement=f["conclusion"],
            **({"formal": claim_formal} if claim_formal else {}),
            source=b.get("source", ""))
    proof = b.get("proof") or {}
    for s in proof.get("steps") or []:
        add("infer", premises=s.get("from") or [], rule=s.get("rule", ""),
            conclusion=s.get("claim", ""), source=proof.get("source", b.get("source", "")))
    for sent in _split_sentences(proof.get("body", "")):
        add("note", body=sent, source=proof.get("source", b.get("source", "")))

    out = {k: v for k, v in b.items()
           if k not in ("declarations", "statement", "formal", "body", "proof")}
    out["steps"] = steps
    if proof.get("provenance"):
        out["proof_provenance"] = proof["provenance"]
    return out


def migrate(base: dict) -> dict:
    base = dict(base)
    base["schema"] = "echo-base/v2"
    base["blocks"] = [migrate_block(b) for b in base.get("blocks") or []]
    return base


def main(src: str, dst: str) -> None:
    p = Path(src)
    base = json.loads(p.read_text(encoding="utf-8"))
    out = migrate(base)
    Path(dst).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"blocks={len(out['blocks'])} steps={sum(len(b['steps']) for b in out['blocks'])}")


if __name__ == "__main__":
    import sys
    main(sys.argv[1], sys.argv[2])
