#!/usr/bin/env python3
"""Install Echo Course Platform into a DSH Desktop profile.

The release is self-contained for the reader/content layer. Lean + Mathlib are
external because they are ~10 GB; use bootstrap-lean.ps1 after installing them.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLUGIN = ROOT / "plugin"
CONTENT = ROOT / "content"
PACKAGE_NAME = "@local/dsh-echo"


def fail(msg: str) -> None:
    raise SystemExit(f"[install] ERROR: {msg}")


def patch_cordis(python_path: str) -> None:
    p = PLUGIN / "cordis.patch.yml"
    if not p.exists():
        fail(f"missing {p}")
    text = p.read_text(encoding="utf-8")
    text, n1 = re.subn(r"(?m)^(\s*repo:\s*).*$", lambda m: m.group(1) + CONTENT.as_posix(), text)
    text, n2 = re.subn(r"(?m)^(\s*python:\s*).*$", lambda m: m.group(1) + python_path, text)
    if not n1 or not n2:
        fail("could not find repo/python fields in plugin/cordis.patch.yml")
    text = re.sub(r"(?m)^(\s*pack:\s*)spike\s*$", r"\1beta-trim", text)
    p.write_text(text, encoding="utf-8")


def ensure_junction(link: Path, target: Path, force: bool) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.exists() or os.path.lexists(link):
        try:
            same = os.path.normcase(str(link.resolve())) == os.path.normcase(str(target.resolve()))
        except OSError:
            same = False
        if same:
            return
        if not force:
            fail(f"{link} already exists; rerun with --force to replace it")
        if link.is_dir() and not link.is_symlink():
            subprocess.run(["cmd", "/c", "rmdir", str(link)], check=False)
        else:
            link.unlink()
    if os.name == "nt":
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True, text=True)
        if r.returncode != 0:
            fail(f"mklink failed: {r.stderr.strip() or r.stdout.strip()}")
    else:
        os.symlink(target, link, target_is_directory=True)


def patch_profile(profile: Path, force: bool) -> None:
    pkg = profile / "package.json"
    if not pkg.exists():
        fail(f"DSH profile not found: {pkg} (start DSH Desktop once first)")
    data = json.loads(pkg.read_text(encoding="utf-8"))
    dsh = data.setdefault("dsh", {})
    prof = dsh.setdefault("profile", {})
    bundles = prof.setdefault("bundles", [])
    if PACKAGE_NAME not in bundles:
        bundles.append(PACKAGE_NAME)
    deps = data.setdefault("dependencies", {})
    deps[PACKAGE_NAME] = "link:" + PLUGIN.as_posix()
    stamp = time.strftime("%Y%m%d-%H%M%S")
    shutil.copy2(pkg, pkg.with_name(pkg.name + ".bak-" + stamp))
    pkg.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ensure_junction(profile / "node_modules" / "@local" / "dsh-echo", PLUGIN, force)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", default=str(Path.home() / ".dsh" / "profiles" / "desktop"))
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--skip-profile", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if not PLUGIN.exists() or not CONTENT.exists():
        fail("run install.py from the unpacked release root (plugin/ and content/ must exist)")
    patch_cordis(Path(args.python).as_posix())
    if not args.skip_profile:
        patch_profile(Path(args.profile), args.force)
        print(f"profile patched: {args.profile}")
    print("plugin: " + str(PLUGIN))
    print("content: " + str(CONTENT))
    print("python: " + args.python)
    print("Next: restart DSH Desktop (or toggle the Echo plugin), then open /plugins/echo/.")


if __name__ == "__main__":
    main()
