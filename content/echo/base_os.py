"""A thin stateful authoring shell for base blocks.

This is NOT a proof assistant. It enforces the *shape* of a block:
Gamma, a target, rule applications, and a closing conclusion. Mathematical
truth and Lean signatures remain the author's / Lean tools' responsibility.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from . import base_append as base_append_mod

BLOCK_KINDS = {
    "definition", "notation", "theorem", "proposition", "lemma", "corollary",
    "example", "counterexample", "note", "proof", "table",
}
RULE_KINDS = {
    "formation", "introduction", "elimination", "computation", "equality", "derived",
}
PROOF_STATUSES = {"proved", "open", "sketch"}
THEOREM_KINDS = {"theorem", "proposition", "lemma", "corollary", "proof"}
STATE_VERSION = 1


def _json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def _load(path: str | Path) -> dict:
    p = Path(path)
    if not p.exists():
        raise ValueError(f"state file not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def _save(state_path: str | Path, state: dict) -> None:
    _json(Path(state_path), state)


def _base(state: dict) -> dict:
    p = Path(state["base"])
    if not p.exists():
        raise ValueError(f"base file not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def _base_refs(state: dict) -> set[str]:
    refs: set[str] = set()
    for blk in _base(state).get("blocks", []):
        for s in blk.get("steps", []):
            refs.add(s["id"])
            if s.get("label"):
                refs.add(s["label"])
    return refs


def _known_refs(state: dict) -> set[str]:
    refs = _base_refs(state)
    for s in state.get("steps", []):
        refs.add(s["id"])
        if s.get("label"):
            refs.add(s["label"])
    return refs


def _next_id(state: dict) -> str:
    return f"{state['block']['id']}.{len(state['steps']) + 1}"


def _append(state: dict, step: dict) -> dict:
    step = {"id": _next_id(state), **step}
    state.setdefault("steps", []).append(step)
    return step


def _require_open(state: dict) -> None:
    if state.get("state") != "open":
        raise ValueError(f"state is {state.get('state')!r}, not 'open'")


def start(base: str, block: str, kind: str, title: str = "", draft=None,
          section: str = "", spine_section: str = "", source: str = "",
          proof_provenance: str = "", state_path: str | None = None,
          statement: str = "", proof_status: str = "") -> dict:
    if kind not in BLOCK_KINDS:
        raise ValueError(f"unknown block kind: {kind!r}")
    if proof_status and proof_status not in PROOF_STATUSES:
        raise ValueError(f"unknown proof_status: {proof_status!r}")
    if not re.fullmatch(r"B\d+", block):
        raise ValueError(f"invalid block id: {block!r}")
    if not base:
        raise ValueError("--base is required")
    bp = Path(base)
    if not bp.exists():
        raise ValueError(f"base file not found: {bp}")
    if state_path is None:
        state_path = str(bp.parent / ".base-os.json")
    if Path(state_path).exists():
        old = _load(state_path)
        same_target = (old.get("base") == str(bp.resolve())
                       and old.get("block", {}).get("id") == block)
        if old.get("state") == "open" and same_target:
            return {"ok": True, "resumed": True, "state": str(Path(state_path).resolve()),
                    "block": block, "status": "open",
                    "gamma": old.get("context", []),
                    "steps": len(old.get("steps", []))}
        if old.get("state") == "open":
            raise ValueError(f"an open state exists for another block/base: {state_path}")
        if old.get("state") == "aborted":
            pass  # allow replacing an aborted attempt
        else:
            raise ValueError(f"state already exists and is {old.get('state')!r}: {state_path}")
    b = json.loads(bp.read_text(encoding="utf-8"))
    if any(x.get("id") == block for x in b.get("blocks", [])):
        raise ValueError(f"duplicate block id: {block}")
    meta = {"id": block, "kind": kind, "title": title,
            "draft": list(draft or []), "section": section,
            "spine_section": spine_section}
    if source:
        meta["source"] = source
    if proof_provenance:
        meta["proof_provenance"] = proof_provenance
    if proof_status:
        meta["proof_status"] = proof_status
    if statement:
        meta["statement"] = statement
    state = {
        "version": STATE_VERSION,
        "base": str(bp.resolve()),
        "block": meta,
        "steps": [],
        "context": [],
        "target": None,
        "imports": [],
        "state": "open",
        "created": time.time(),
    }
    _save(state_path, state)
    return {"ok": True, "state": str(Path(state_path).resolve()),
            "block": block, "status": "open", "gamma": []}


def _check_proves(state: dict, proves: str, formula: str) -> None:
    if not proves:
        return
    claim = next((s for s in state["steps"] if s.get("id") == proves), None)
    if not claim or claim.get("kind") != "claim":
        raise ValueError(f"--proves must name a claim step: {proves}")
    if claim.get("formula") != formula:
        raise ValueError("--proves claim formula does not match this conclusion")
    if any(s.get("proves") == proves for s in state["steps"]):
        raise ValueError(f"claim already proved: {proves}")


def add_step(state_path: str, kind: str, formula: str = "", label: str = "",
             rule: str = "", rule_kind: str = "", anchor: str = "",
             premises=None, body: str = "", aux: bool = False,
             proves: str = "", source: str = "") -> dict:
    state = _load(state_path)
    _require_open(state)
    if kind in {"declare", "assume", "define", "claim", "import"} and not (formula or body):
        raise ValueError("formula is required")
    if kind == "declare":
        if ":" not in formula:
            raise ValueError("declare formula must be of the form x : A")
        step = _append(state, {"kind": "declare", "formula": formula})
        state["context"].append(step["id"])
    elif kind == "assume":
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", label or ""):
            raise ValueError("assume label must be ASCII identifier")
        if any(s.get("label") == label for s in state["steps"]):
            raise ValueError(f"duplicate assume label: {label}")
        step = _append(state, {"kind": "assume", "label": label, "formula": formula})
        state["context"].append(step["id"])
    elif kind == "define":
        if ":=" not in formula or ":" not in formula.split(":=")[0]:
            raise ValueError("define formula must be of the form c : A := t")
        step = _append(state, {"kind": "define", "formula": formula})
    elif kind == "claim":
        if state.get("target") and not aux:
            raise ValueError("target is already set; add --aux for an auxiliary claim")
        step = _append(state, {"kind": "claim", "formula": formula})
        if not state.get("target"):
            state["target"] = step["id"]
    elif kind == "infer":
        if not rule or rule_kind not in RULE_KINDS:
            raise ValueError("infer requires --rule and a valid --rule-kind")
        if state["block"]["kind"] in THEOREM_KINDS and not state.get("target"):
            raise ValueError("theorem-like block must set --claim before infer")
        refs = list(premises or [])
        known = _known_refs(state)
        missing = [r for r in refs if r not in known]
        if missing:
            raise ValueError(f"unknown premises: {missing}")
        ro = {"label": rule, "kind": rule_kind}
        if anchor:
            ro["anchor"] = anchor
        _check_proves(state, proves, formula)
        rec = {"kind": "infer", "formula": formula, "premises": refs, "rule": ro}
        if proves:
            rec["proves"] = proves
        step = _append(state, rec)
    elif kind == "compute":
        if not formula:
            raise ValueError("compute formula is required")
        ro = {"label": rule or "definition unfolding", "kind": "computation"}
        if anchor:
            ro["anchor"] = anchor
        _check_proves(state, proves, formula)
        rec = {"kind": "compute", "formula": formula, "rule": ro}
        if proves:
            rec["proves"] = proves
        step = _append(state, rec)
    elif kind == "note":
        if not body:
            raise ValueError("note body is required")
        step = _append(state, {"kind": "note", "body": body})
    elif kind == "import":
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.]*", label or ""):
            raise ValueError("import label must be ASCII identifier")
        if any(s.get("label") == label for s in state["steps"]):
            raise ValueError(f"duplicate import label: {label}")
        rec = {"kind": "import", "label": label, "formula": formula}
        if source:
            rec["source"] = source
        if anchor:
            rec["anchor"] = anchor
        step = _append(state, rec)
    else:
        raise ValueError(f"unknown step kind: {kind}")
    _save(state_path, state)
    return {"ok": True, "step": step, "gamma": state["context"],
            "target": state.get("target"), "steps": len(state["steps"])}


def set_statement(state_path: str, text: str) -> dict:
    state = _load(state_path)
    _require_open(state)
    if not (text or "").strip():
        raise ValueError("statement text is empty")
    state["block"]["statement"] = text
    _save(state_path, state)
    return {"ok": True, "block": state["block"]["id"], "statement": text}


def import_ref(state_path: str, step: str) -> dict:
    state = _load(state_path)
    _require_open(state)
    if not step:
        raise ValueError("--step is required")
    if step not in _base_refs(state):
        raise ValueError(f"not a prior base step/label: {step}")
    imports = state.setdefault("imports", [])
    if step not in imports:
        imports.append(step)
    _save(state_path, state)
    return {"ok": True, "imports": imports}


def undo(state_path: str) -> dict:
    state = _load(state_path)
    _require_open(state)
    if not state["steps"]:
        raise ValueError("no steps to undo")
    removed = state["steps"].pop()
    if removed["id"] in state.get("context", []):
        state["context"].remove(removed["id"])
    if state.get("target") == removed["id"]:
        state["target"] = None
    _save(state_path, state)
    return {"ok": True, "removed": removed["id"], "steps": len(state["steps"]),
            "target": state.get("target")}


def show(state_path: str, as_json: bool = False) -> dict | str:
    state = _load(state_path)
    if as_json:
        return state
    lines = [f"Block {state['block']['id']} [{state['block']['kind']}]",
             "state: " + state["state"]]
    if state["block"].get("statement"):
        lines.append("statement: " + state["block"]["statement"])
    lines.append("Γ:")
    by_id = {s["id"]: s for s in state["steps"]}
    for sid in state["context"]:
        s = by_id[sid]
        extra = f"  [{s['label']}]" if s.get("label") else ""
        lines.append(f"  {sid} {s['kind']:<8}{extra}  {s.get('formula','')}")
    if state.get("imports"):
        lines.append("imports:")
        for x in state["imports"]:
            lines.append(f"  {x}")
    lines.append("target:")
    if state.get("target") and state["target"] in by_id:
        s = by_id[state["target"]]
        lines.append(f"  {state['target']} claim  {s.get('formula','')}")
    else:
        lines.append("  <unset>")
    lines.append("steps:")
    for s in state["steps"]:
        if s["id"] in state["context"] or s["id"] == state.get("target"):
            continue
        lines.append(f"  {s['id']} {s['kind']:<8}{s.get('formula') or s.get('body','')}")
    lines.append("open obligations:")
    claims = [s for s in state["steps"] if s.get("kind") == "claim"]
    open_claims = [c for c in claims
                   if not any(s.get("proves") == c["id"] for s in state["steps"])]
    if open_claims:
        for c in open_claims:
            lines.append(f"  {c['id']} claim  {c.get('formula','')}")
    else:
        lines.append("  none")
    return "\n".join(lines)


def check(state: dict) -> list[str]:
    errs: list[str] = []
    if state.get("state") != "open":
        errs.append(f"state is {state.get('state')!r}")
    blk = state.get("block", {})
    bid = blk.get("id", "")
    if not re.fullmatch(r"B\d+", bid):
        errs.append("invalid block id")
    if blk.get("kind") not in BLOCK_KINDS:
        errs.append(f"invalid block kind: {blk.get('kind')!r}")
    if blk.get("kind") in {"definition", "theorem", "proposition", "lemma",
                           "corollary", "example", "counterexample", "proof"} and not blk.get("statement"):
        errs.append("block statement is required")
    steps = state.get("steps", [])
    ids = [s.get("id") for s in steps]
    if len(ids) != len(set(ids)):
        errs.append("duplicate step id")
    labels = [s.get("label") for s in steps if s.get("kind") == "assume"]
    if len(labels) != len(set(labels)):
        errs.append("duplicate assume label")
    for imp in state.get("imports", []):
        if imp not in _base_refs(state):
            errs.append(f"import is not a prior base step/label: {imp!r}")
    known = _base_refs(state)
    for s in steps:
        for ref in s.get("premises") or []:
            if ref not in known:
                errs.append(f"{s.get('id')}: premise {ref!r} is not a prior step/label")
        known.add(s["id"])
        if s.get("label"):
            known.add(s["label"])
    target = state.get("target")
    claims = [s for s in steps if s.get("kind") == "claim"]
    proof_status = blk.get("proof_status", "proved")
    if proof_status not in PROOF_STATUSES:
        errs.append(f"invalid proof_status: {proof_status!r}")
    if blk.get("kind") in THEOREM_KINDS:
        if not target:
            errs.append("theorem-like block has no claim target")
        else:
            t = next((s for s in steps if s.get("id") == target), None)
            if not t:
                errs.append("target step not found")
            elif t.get("kind") != "claim":
                errs.append("target is not a claim")
    # open/sketch blocks may state targets without discharging them
    must_prove = proof_status not in {"open", "sketch"}
    if must_prove:
        for claim in claims:
            cid = claim.get("id")
            p = next((s for s in steps if s.get("proves") == cid), None)
            if not p:
                errs.append(f"{cid}: claim has no --proves discharge")
            elif p.get("formula") != claim.get("formula"):
                errs.append(f"{cid}: discharge formula does not match claim")
    if blk.get("kind") in THEOREM_KINDS and target and must_prove:
        proofs = [s for s in steps if s.get("kind") in {"infer", "compute"}]
        if not proofs:
            errs.append("theorem-like block has no infer/compute proof")
        elif proofs[-1].get("formula") != next(
                (s.get("formula") for s in steps if s.get("id") == target), None):
            errs.append("last proof step does not close to target claim")
    if blk.get("kind") == "definition":
        if not any(s.get("kind") == "define" for s in steps):
            errs.append("definition block has no define step")
    for s in steps:
        if s.get("kind") == "infer":
            ro = s.get("rule")
            if not isinstance(ro, dict) or ro.get("kind") not in RULE_KINDS:
                errs.append(f"{s.get('id')}: infer lacks valid rule.kind")
    return errs


def commit(state_path: str) -> dict:
    state = _load(state_path)
    _require_open(state)
    errs = check(state)
    if errs:
        raise ValueError("check failed: " + "; ".join(errs))
    base_path = Path(state["base"])
    base = json.loads(base_path.read_text(encoding="utf-8"))
    block = dict(state["block"])
    block["steps"] = state["steps"]
    if state.get("imports"):
        block["imports"] = state["imports"]
    out = base_path.parent / "blocks" / f"{block['id']}.json"
    _json(out, block)
    r = base_append_mod.append(base_path, out)
    state["state"] = "closed"
    state["committed_at"] = time.time()
    _save(state_path, state)
    return {"ok": True, **r, "block_file": str(out), "state": state_path}


def abort(state_path: str) -> dict:
    state = _load(state_path)
    state["state"] = "aborted"
    _save(state_path, state)
    return {"ok": True, "state": state_path, "status": "aborted"}


def check_path(state_path: str) -> dict:
    state = _load(state_path)
    errs = check(state)
    return {"ok": not errs, "errors": errs, "state": state_path}
