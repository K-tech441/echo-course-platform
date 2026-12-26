"""Append one base block into the live base.json.

The base is not assembled at the end: after each block is accepted, the Lead
appends it immediately; the next worker reads the current base as its past.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


def append(base_path: str | Path, block_path: str | Path) -> dict:
    bp = Path(base_path)
    base = json.loads(bp.read_text(encoding="utf-8"))
    block = json.loads(Path(block_path).read_text(encoding="utf-8"))

    bid = block.get("id", "")
    if not re.fullmatch(r"B\d+", bid):
        raise ValueError(f"invalid block id: {bid!r}")
    if any(b.get("id") == bid for b in base.get("blocks", [])):
        raise ValueError(f"duplicate block id: {bid}")
    if not block.get("steps"):
        raise ValueError(f"block {bid} has no steps")

    existing_steps = {s.get("id") for b in base.get("blocks", []) for s in b.get("steps", [])}
    for s in block["steps"]:
        sid = s.get("id", "")
        if not re.fullmatch(rf"{bid}\.\d+", sid):
            raise ValueError(f"step id {sid!r} does not belong to {bid}")
        if sid in existing_steps:
            raise ValueError(f"duplicate step id: {sid}")

    base.setdefault("blocks", []).append(block)
    bp.write_text(json.dumps(base, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"blocks": len(base["blocks"]), "block": bid,
            "steps": sum(len(b.get("steps", [])) for b in base["blocks"])}


if __name__ == "__main__":
    import sys
    print(append(sys.argv[1], sys.argv[2]))
