#!/usr/bin/env python3
"""Aggregate beta packs into a module catalog and module-level roadmap."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from echo import imports  # noqa: E402


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    packs = []
    for d in sorted((ROOT / "packs" / "validation").glob("beta-*")):
        mp = d / "manifest.json"
        if not mp.exists():
            continue
        m = load(mp)
        audit_p = d / "reports" / "audit.json"
        audit = load(audit_p) if audit_p.exists() else {}
        units_p = d / "units.json"
        units = load(units_p).get("units", []) if units_p.exists() else []
        stages = {
            "inventory": (d / "full_statement_inventory.json").exists(),
            "architecture": (d / "architecture.json").exists(),
            "proof_loop": (d / "proof_loop" / "lean" / "All.lean").exists(),
            "audit": bool(audit.get("all_checks_ok")),
            "preview": (d / "preview.html").exists(),
            "echo": (d / "echo" / "lecture.html").exists(),
        }
        packs.append({
            "module": m.get("module"),
            "pack": d.relative_to(ROOT).as_posix(),
            "declarations": len(units),
            "stages": stages,
            "audit": {
                "coverage_ok": audit.get("coverage_ok"),
                "compile_all_exit_zero": audit.get("compile_all_exit_zero"),
                "type_check_all_exit_zero": audit.get("type_check_all_exit_zero"),
                "reader_issues": audit.get("reader_issues", []),
                "all_checks_ok": audit.get("all_checks_ok"),
            },
            "preview": f"{d.relative_to(ROOT).as_posix()}/preview.html" if (d / "preview.html").exists() else None,
        })
    modules = [p["module"] for p in packs if p["module"]]
    direct = imports.dag(modules, transitive=False)
    trans = imports.dag(modules, transitive=True)
    order, cycles = imports.topo(modules, trans, {m: 0 for m in modules})
    catalog = {
        "schema_version": "beta-catalog/v1",
        "modules": packs,
        "summary": {
            "module_count": len(packs),
            "audit_ok": sum(1 for p in packs if p["stages"]["audit"]),
            "preview": sum(1 for p in packs if p["stages"]["preview"]),
            "echo": sum(1 for p in packs if p["stages"]["echo"]),
            "declarations": sum(p["declarations"] for p in packs),
        },
    }
    roadmap = {
        "schema_version": "beta-module-roadmap/v1",
        "modules": modules,
        "edges": direct,
        "transitive": trans,
        "order": order,
        "cycles": cycles,
        "note": "module-level import roadmap; reader/course ordering is a separate layer",
    }
    (ROOT / "packs" / "validation" / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (ROOT / "packs" / "validation" / "module_roadmap.json").write_text(
        json.dumps(roadmap, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    lines = [
        "# beta module catalog", "",
        "| module | declarations | inventory | architecture | proof | audit | preview | echo |",
        "|---|---:|---|---|---|---|---|---|",
    ]
    for p in packs:
        s = p["stages"]
        lines.append(
            f"| `{p['module']}` | {p['declarations']} | "
            f"{s['inventory']} | {s['architecture']} | {s['proof_loop']} | "
            f"{s['audit']} | {s['preview']} | {s['echo']} |"
        )
    lines += ["", "## module roadmap", "", "```text", *order, "```", ""]
    (ROOT / "packs" / "validation" / "catalog.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(catalog["summary"], ensure_ascii=False, indent=2))
    print("order:", order)
    print("cycles:", cycles)


if __name__ == "__main__":
    main()
