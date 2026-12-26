#!/usr/bin/env python3
"""Patch beta pack manifests to local Lean project / Mathlib paths."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--content", default=None)
    ap.add_argument("--lean-project", required=True)
    ap.add_argument("--mathlib", default="")
    ap.add_argument("--lake", default="lake")
    args = ap.parse_args()
    content = Path(args.content).resolve() if args.content else Path(__file__).resolve().parents[1]
    lean_project = Path(args.lean_project).resolve()
    mathlib = Path(args.mathlib).resolve() if args.mathlib else lean_project / ".lake" / "packages" / "mathlib"
    if not lean_project.exists():
        raise SystemExit(f"Lean project not found: {lean_project}")
    if not mathlib.exists():
        raise SystemExit(f"Mathlib not found: {mathlib}")
    changed = 0
    for mp in sorted((content / "packs" / "validation").glob("beta-*/manifest.json")):
        m = json.loads(mp.read_text(encoding="utf-8"))
        mod = m.get("source_import")
        if not mod:
            continue
        src = mathlib / (mod.replace(".", "/") + ".lean")
        m["source"] = str(src)
        m["lean_project"] = str(lean_project)
        m["lake"] = args.lake
        mp.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if not src.exists():
            print(f"WARN missing source: {src}")
        changed += 1
    print(f"updated {changed} manifests in {content / 'packs' / 'validation'}")


if __name__ == "__main__":
    main()
