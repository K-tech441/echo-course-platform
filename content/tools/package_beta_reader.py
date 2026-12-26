#!/usr/bin/env python3
"""Package the beta reader: DSH plugin + beta packs + docs + tools."""
from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PLUGIN = Path(r"D:\deepseek工作区\dsh-bundles\dsh-echo")
PACKS = ["beta-dirac-def", "beta-outermeasure", "beta-trim"]
PACK_ITEMS = [
    "manifest.json",
    "units.json",
    "units",
    "proof_loop/lean",
    "proof_loop/proof_nl",
    "preview.html",
    "assets/katex",
    "echo/base.json",
    "echo/teach.json",
    "echo/lecture.json",
    "echo/lecture.html",
    "echo/katex",
    "full_statement_inventory.json",
    "full_statement_inventory.md",
    "architecture.json",
    "architecture.md",
    "reports/audit.json",
    "reports/coverage.json",
    "reports/compile.json",
    "reports/type_check.json",
]
TOOLS = ["beta_pipeline.py", "beta_to_echo.py", "beta_catalog.py"]
DOCS = ["reader-system-framework.md", "course-session-architecture.md", "beta-cli.md", "environment-dependencies.md"]
PLUGIN_IGNORE = {"node_modules", ".git", "__pycache__"}


def copy_tree(zf: zipfile.ZipFile, src: Path, dst: str, ignore_dirs=()):
    if src.is_file():
        zf.write(src, dst)
        return
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        if any(x in p.parts for x in ignore_dirs):
            continue
        rel = p.relative_to(src).as_posix()
        zf.write(p, f"{dst}/{rel}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", default=str(DEFAULT_PLUGIN))
    ap.add_argument("--out", default=str(ROOT / "dist" / "beta-reader.zip"))
    args = ap.parse_args()
    plugin = Path(args.plugin)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not plugin.exists():
        raise SystemExit(f"plugin not found: {plugin}")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        copy_tree(zf, plugin, "plugin", PLUGIN_IGNORE)
        for pack in PACKS:
            root = ROOT / "packs" / "validation" / pack
            for item in PACK_ITEMS:
                p = root / item
                if p.exists():
                    copy_tree(zf, p, f"content/packs/validation/{pack}/{item}")
        for name in ["catalog.json", "catalog.md", "module_roadmap.json"]:
            p = ROOT / "packs" / "validation" / name
            if p.exists():
                zf.write(p, f"content/packs/validation/{name}")
        courses = ROOT / "courses"
        if courses.exists():
            for p in sorted(courses.rglob("*")):
                if p.is_file():
                    zf.write(p, "content/courses/" + p.relative_to(courses).as_posix())
        for name in TOOLS:
            p = ROOT / "tools" / name
            if p.exists():
                zf.write(p, f"tools/{name}")
        for name in DOCS:
            p = ROOT / "docs" / name
            if p.exists():
                zf.write(p, f"docs/{name}")
        for name in ["README.md", "docs/legacy.md"]:
            p = ROOT / name
            if p.exists():
                zf.write(p, f"root/{name}")
        install = """# Beta Reader package

This zip contains:

- `plugin/` — DSH Echo plugin (Beta Reader + lesson viewer + selection question);
- `content/packs/validation/` — three beta packs, catalog and module roadmap;
- `tools/` — generic beta pipeline, Echo adapter, catalog builder;
- `docs/` — reader/system framework and beta CLI reference.

## Install

1. Unpack this archive.
2. Install/link `plugin/` as a DSH bundle (see `plugin/README.md`).
3. Edit `plugin/cordis.patch.yml`: set `repo` to the absolute path of `content/`.
   Set `python` to a Python executable if needed (the bridge only uses stdlib).
4. Restart DSH or toggle the plugin once.
5. Open `/plugins/echo/` (course page; example: 测度论).

## Reader routes

```text
/plugins/echo/                       course page
/plugins/echo/module.html?course=measure-theory&module=outermeasure
/plugins/echo/beta.html              module catalog
/plugins/echo/beta/<pack>/preview.html
/plugins/echo/beta/<pack>/echo/lecture.html
/plugins/echo/lesson.html?source=beta&pack=<pack>&unit=U001
```

The old `spike` web page and `/api/status|plan|frontier|render` routes are retired.
"""
        zf.writestr("INSTALL.md", install)
        zf.writestr("PACKAGE.json", json.dumps({
            "name": "beta-reader",
            "packs": PACKS,
            "plugin": "plugin",
            "content": "content",
            "tools": TOOLS,
        }, ensure_ascii=False, indent=2))
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
