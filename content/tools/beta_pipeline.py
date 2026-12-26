#!/usr/bin/env python3
"""Generic beta-pack CLI.

A beta pack is a directory containing a manifest (default: manifest.json),
a units data file referenced by the manifest, and Lean proof files.

The CLI contains NO module-specific unit content. All module data comes from
the pack's JSON data files.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

DECL_RE = re.compile(
    r"^\s*(?:(?:private|protected|noncomputable|partial|unsafe)\s+)*"
    r"(theorem|lemma|def|instance|structure|class|inductive|opaque|axiom|abbrev)\b(.*)$"
)
FORBIDDEN_READER = [
    r"measureTrim", r"Measure\.trim", r"MeasureTheory", r"OuterMeasure", r"MeasurableSet",
    r"SigmaFinite", r"IsFiniteMeasure", r"toMeasurable", r"spanningSets", r"\bMeasure\b",
    r"\bSet\b", r"\bProp\b", r"\bType\b", r"ENNReal", r"\bhm\b", r"\bhf\b", r"\bhs\b",
    r"\bhfg\b", r"`", r"\bsimp\b", r"\brw\b", r"\bexact\b", r"\bcalc\b", r"\bext\b",
]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def pack_manifest(pack: Path) -> dict:
    p = pack / "manifest.json"
    if not p.exists():
        raise SystemExit(f"manifest not found: {p}")
    return load_json(p)


def safe_rmtree(path: Path) -> None:
    if not path.exists():
        return
    def onerror(func, p, exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except OSError:
            pass
    shutil.rmtree(path, onerror=onerror)


def units_data(pack: Path, manifest: dict) -> list[dict]:
    p = pack / manifest.get("units", "units.json")
    d = load_json(p)
    return d.get("units", d.get("nodes", []))


def source_groups(source: Path) -> list[dict]:
    out = []
    for i, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
        m = DECL_RE.match(line)
        if not m:
            continue
        kind = m.group(1)
        rest = m.group(2).strip()
        if kind == "instance" and rest[:1] in ("(", "[", "{"):
            name = f"(anonymous instance at line {i})"
        else:
            name = rest.split()[0] if rest else "(anonymous)"
        out.append({"line": i, "kind": kind, "name": name})
    return out


def lean_path(pack: Path, rel: str) -> Path:
    p = Path(rel)
    return p if p.is_absolute() else pack / p


def run_lean(manifest: dict, path: Path) -> dict:
    lake = manifest.get("lake") or "lake"
    project = manifest["lean_project"]
    cmd = [lake, "env", "lean", str(path.resolve())]
    proc = subprocess.run(cmd, cwd=project, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {
        "file": str(path),
        "command": " ".join(cmd),
        "cwd": project,
        "exit_code": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }


def cmd_coverage(pack: Path) -> dict:
    m = pack_manifest(pack)
    src = Path(m["source"])
    units = units_data(pack, m)
    src_import = m.get("source_import")
    if not src_import:
        raise SystemExit("manifest missing source_import")
    probe = pack / "reports" / "coverage_probe.lean"
    probe.parent.mkdir(parents=True, exist_ok=True)
    probe.write_text(f"""import Lean
import {src_import}
open Lean Meta
#eval show MetaM Unit from do
  let env ← getEnv
  let some idx := env.getModuleIdx? `{src_import} | throwError "module not found: {src_import}"
  let md := env.header.moduleData[idx]!
  for n in md.constNames do
    if ← isAutoDeclOrPrivate_Internal n then
      logInfo m!"COVERAGE_AUTO|{{n}}"
    else
      logInfo m!"COVERAGE_DECL|{{n}}"
""", encoding="utf-8")
    run = run_lean(m, probe)
    env_names = []
    for line in (run.get("stdout", "") + "\n" + run.get("stderr", "")).splitlines():
        line = line.strip()
        if line.startswith("COVERAGE_DECL|"):
            env_names.append(line.split("|", 1)[1].strip())
    if run["exit_code"] != 0 and not env_names:
        raise SystemExit("lean coverage probe failed: " + run.get("stderr", "")[-2000:])
    src_names = set(env_names)
    unit_names = {_lean_name(u.get("full_name", "")) for u in units if u.get("full_name")}
    unit_by_name = {_lean_name(u.get("full_name", "")): u for u in units if u.get("full_name")}
    # 结构/类自动生成的常量（构造子、投影、rec）以及 syntax/elab 产物，按
    # beta-pipeline 的约定挂在父 unit 的 `generated` 字段里，不单独占 unit。
    gen_to_unit = {}
    for u in units:
        for g in (u.get("generated") or []):
            gn = _lean_name(str(g))
            if gn:
                gen_to_unit[gn] = u
    covered_names = unit_names | set(gen_to_unit)
    src_lines = []
    for name in sorted(src_names):
        u = unit_by_name.get(name) or gen_to_unit.get(name)
        src_lines.append({
            "name": name,
            "unit_id": u.get("id") if u else None,
            "line": u.get("line") if u else None,
        })
    result = {
        "source": str(src),
        "module": m.get("module"),
        "source_declaration_groups": len(src_names),
        "unit_count": len(units),
        "backend": "lean_environment",
        "lean_probe": str(probe),
        "source_groups": src_lines,
        "generated_count": len(src_names & set(gen_to_unit)),
        "source_names_missing_from_units": sorted(src_names - covered_names),
        "unit_names_not_in_source": sorted(unit_names - src_names),
        "generated_names_not_in_source": sorted(set(gen_to_unit) - src_names),
    }
    result["coverage_ok"] = (
        not result["source_names_missing_from_units"]
        and not result["unit_names_not_in_source"]
    )
    write_json(pack / "reports" / "coverage.json", result)
    print(json.dumps({k: result[k] for k in [
        "source_declaration_groups", "unit_count", "source_names_missing_from_units",
        "unit_names_not_in_source", "coverage_ok"]}, ensure_ascii=True, indent=2))
    return result


def cmd_scaffold(pack: Path, force: bool = False) -> dict:
    """Generate a units.json skeleton from the Lean environment."""
    m = pack_manifest(pack)
    src_import = m.get("source_import")
    if not src_import:
        raise SystemExit("manifest missing source_import")
    probe = pack / "reports" / "scaffold_probe.lean"
    probe.parent.mkdir(parents=True, exist_ok=True)
    probe.write_text(f"""import Lean
import {src_import}
open Lean Meta
#eval show MetaM Unit from do
  let env ← getEnv
  let some idx := env.getModuleIdx? `{src_import} | throwError "module not found: {src_import}"
  let md := env.header.moduleData[idx]!
  for n in md.constNames do
    let auto ← isAutoDeclOrPrivate_Internal n
    let some ci := env.find? n | continue
    let kind := match ci with
      | .defnInfo _ => "def"
      | .thmInfo _ => "theorem"
      | .axiomInfo _ => "axiom"
      | .opaqueInfo _ => "opaque"
      | .quotInfo _ => "quot"
      | .inductInfo _ => "inductive"
      | .ctorInfo _ => "ctor"
      | .recInfo _ => "rec"
    let line := ((← findDeclarationRanges? n).map (fun r => r.range.pos.line)).getD 0
    let ty := (← ppExpr ci.type).pretty.replace "\\n" " "
    let parent := match ci with
      | .ctorInfo v => v.induct.toString
      | .recInfo v => (v.all.head?.map (fun x => x.toString)).getD ""
      | _ => (env.getProjectionStructureName? n).map (fun x => x.toString) |>.getD ""
    let syntaxLike := n.toString.contains "«term" || n.toString.contains "_aux"
    logInfo m!"SCAFFOLD|{{n}}|{{kind}}|{{auto}}|{{line}}|{{parent}}|{{syntaxLike}}|{{ty}}"
""", encoding="utf-8")
    run = run_lean(m, probe)
    rows = []
    for line in (run.get("stdout", "") + "\n" + run.get("stderr", "")).splitlines():
        line = line.strip()
        if not line.startswith("SCAFFOLD|"):
            continue
        parts = line.split("|", 7)
        if len(parts) < 8:
            continue
        rows.append({
            "full_name": parts[1], "kind": parts[2], "auto": parts[3] == "true",
            "line": int(parts[4] or 0), "parent": parts[5],
            "syntax": parts[6] == "true", "type": parts[7],
        })
    if not rows:
        raise SystemExit("lean scaffold probe produced no declarations: " + run.get("stderr", "")[-1000:])
    rows = [r for r in rows if not r["auto"]]
    rows.sort(key=lambda x: (x["line"] or 10**9, x["full_name"]))
    def is_generated(r):
        return r["kind"] in ("ctor", "rec") or bool(r["parent"]) or r["syntax"]
    source_rows = [r for r in rows if not is_generated(r)]
    generated_rows = [r for r in rows if is_generated(r)]
    units = []
    by_name = {}
    by_line = {}
    for i, row in enumerate(source_rows, 1):
        name = row["full_name"]
        unit = {
            "id": f"U{i:03d}",
            "source_name": name.split(".")[-1],
            "full_name": _lean_name(name),
            "local_name": "",
            "kind": row["kind"],
            "line": row["line"],
            "visibility": "",
            "attributes": [],
            "statement_formal": row["type"],
            "statement_nl": "",
            "context_nl_items": [],
            "title_nl": "",
            "role": "math_core",
            "proof_nl": "",
            "proof_script": "",
            "lean_file": "",
            "lean_name": "",
            "generated": [],
            "notes": "TODO",
        }
        units.append(unit)
        by_name[_lean_name(name)] = unit
        if row["line"]:
            by_line.setdefault(row["line"], unit)
    orphans = []
    for row in generated_rows:
        name = _lean_name(row["full_name"])
        parent = _lean_name(row["parent"]) if row["parent"] else ""
        unit = by_name.get(parent) or by_line.get(row["line"])
        if unit is not None:
            unit["generated"].append(name)
        else:
            orphans.append(row)
    for row in orphans:
        name = _lean_name(row["full_name"])
        unit = {
            "id": f"G{len(units) + 1:03d}",
            "source_name": name.split(".")[-1],
            "full_name": name,
            "local_name": "",
            "kind": row["kind"],
            "line": row["line"],
            "visibility": "",
            "attributes": [],
            "statement_formal": row["type"],
            "statement_nl": "",
            "context_nl_items": [],
            "title_nl": "",
            "role": "generated",
            "proof_nl": "",
            "proof_script": "",
            "lean_file": "",
            "lean_name": "",
            "generated": [],
            "notes": "generated; parent not found",
        }
        units.append(unit)
    target = pack / m.get("units", "units.json")
    if target.exists() and not force:
        target = pack / "units.scaffold.json"
    write_json(target, {"module": m.get("module"), "units": units})
    # A separate, non-compiling skeleton: it gives the author the source
    # import and one anchor comment per unit without guessing local names.
    all_lean = pack / m.get("all_lean", "proof_loop/lean/All.lean")
    all_target = all_lean
    if all_lean.exists() and not force:
        all_target = all_lean.with_name(all_lean.stem + ".scaffold.lean")
    all_target.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"import {src_import}",
        "",
        "/-!",
        "Scaffold generated by `beta_pipeline.py scaffold`.",
        "Add local restatements and proof scripts below; this file is a starting",
        "point, not a completed proof module.",
        "-/",
        "",
    ]
    for u in units:
        lines.append(f"-- {u['id']} · {u['full_name']} (source line {u['line']})")
        lines.append("-- TODO: local restatement")
        lines.append("")
    all_target.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {target} ({len(units)} skeleton units)")
    return {"units": len(units), "generated": len(generated_rows), "orphan_generated": len(orphans),
            "path": str(target), "all_lean": str(all_target)}


def cmd_lint(pack: Path) -> dict:
    m = pack_manifest(pack)
    units = units_data(pack, m)
    errors = []
    warnings = []
    ids = set()
    names = set()
    always = ("id", "source_name", "full_name", "local_name", "kind", "line",
              "statement_formal", "statement_nl", "title_nl", "role", "proof_nl",
              "proof_script", "lean_file", "lean_name")
    for u in units:
        uid = u.get("id")
        if uid in ids:
            errors.append({"id": uid, "field": "id", "error": "duplicate id"})
        ids.add(uid)
        fname = u.get("full_name")
        if fname in names:
            errors.append({"id": uid, "field": "full_name", "error": "duplicate full_name"})
        names.add(fname)
        for field in always:
            val = u.get(field)
            if val is None or val == "" or (isinstance(val, list) and not val):
                errors.append({"id": uid, "field": field, "error": "missing/empty"})
        if not u.get("context_nl_items"):
            warnings.append({"id": uid, "field": "context_nl_items", "warning": "empty"})
        if not isinstance(u.get("context_nl_items", []), list):
            errors.append({"id": uid, "field": "context_nl_items", "error": "must be list"})
        kind = u.get("kind", "")
        if kind in ("theorem", "lemma", "instance") and not str(u.get("proof_nl", "")).strip():
            errors.append({"id": uid, "field": "proof_nl", "error": "empty proof for theorem/lemma/instance"})
    out = {"module": m.get("module"), "units": len(units), "ok": not errors,
           "errors": errors, "warnings": warnings}
    write_json(pack / "reports" / "lint.json", out)
    print(json.dumps({"units": len(units), "ok": out["ok"],
                      "errors": errors[:20], "warnings": warnings[:10]}, ensure_ascii=True, indent=2))
    return out


def _prepare_lake_project(pack: Path, m: dict):
    lean_root = pack / m.get("lean_root", "proof_loop/lean")
    project = pack / "reports" / "lake_check"
    project.mkdir(parents=True, exist_ok=True)
    for child in project.iterdir():
        if child.name == ".lake":
            continue
        if child.is_dir():
            safe_rmtree(child)
        else:
            child.unlink()
    packages = project / ".lake" / "packages"
    main_packages = Path(m["lean_project"]) / ".lake" / "packages"
    if not os.path.lexists(packages) and main_packages.exists():
        (project / ".lake").mkdir(parents=True, exist_ok=True)
        if os.name == "nt":
            subprocess.run(
                ["cmd", "/c", "mklink", "/J", str(packages), str(main_packages)],
                capture_output=True, text=True
            )
        else:
            os.symlink(main_packages, packages, target_is_directory=True)
    all_rel = Path(m.get("all_lean", "proof_loop/lean/All.lean"))
    try:
        all_rel = all_rel.relative_to(Path(m.get("lean_root", "proof_loop/lean")))
    except ValueError:
        pass
    all_module = ".".join(all_rel.with_suffix("").parts)
    copied = []
    if lean_root.exists():
        for src in lean_root.rglob("*.lean"):
            rel = src.relative_to(lean_root)
            dst = project / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(".".join(rel.with_suffix("").parts))
    toolchain = Path(m["lean_project"]) / "lean-toolchain"
    if toolchain.exists():
        shutil.copy2(toolchain, project / "lean-toolchain")
    mathlib_path = m.get("mathlib_path") or str(Path(m["lean_project"]) / ".lake" / "packages" / "mathlib")
    globs = []
    for mod in sorted(set(copied + ["Check"])):
        globs.append(f'"{mod}"')
        globs.append(f'"{mod}.*"')
    lake_toml = f'''name = "beta_check"
version = "0.1.0"
defaultTargets = ["Check.lean"]
[[require]]
name = "mathlib"
path = "{Path(mathlib_path).as_posix()}"
[[lean_lib]]
name = "BetaCheck"
globs = [{", ".join(globs)}]
'''
    (project / "lakefile.toml").write_text(lake_toml, encoding="utf-8")
    return project, lean_root, all_module


def cmd_compile(pack: Path) -> dict:
    m = pack_manifest(pack)
    files = m.get("lean_files") or [m.get("all_lean", "proof_loop/lean/All.lean")]
    project, lean_root, _ = _prepare_lake_project(pack, m)
    results = {}
    lean_root_rel = Path(m.get("lean_root", "proof_loop/lean"))
    for rel in files:
        p = lean_path(pack, rel)
        if not p.exists():
            results[rel] = {"file": str(p), "missing": True, "exit_code": 1}
            continue
        try:
            target = Path(rel).relative_to(lean_root_rel).as_posix()
        except ValueError:
            target = Path(rel).name
        lake = m.get("lake") or "lake"
        proc = subprocess.run(
            [lake, "build", target], cwd=project, capture_output=True,
            text=True, encoding="utf-8", errors="replace"
        )
        r = {
            "file": str(p),
            "command": f"{lake} build {target}",
            "cwd": str(project),
            "exit_code": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
        }
        text = p.read_text(encoding="utf-8")
        hits = []
        for pat in (r"\bsorry\b", r"\badmit\b", r"\bnative_decide\b"):
            if re.search(pat, text):
                hits.append(pat.strip("\\b"))
        if re.search(r"^\s*axiom\b", text, flags=re.M):
            hits.append("axiom")
        r["forbidden_hits"] = hits
        results[rel] = r
        print(f"{rel}: exit={r['exit_code']}")
    out = {
        "lean_project": m["lean_project"],
        "lake_project": str(project),
        "files": results,
        "all_exit_zero": all(v.get("exit_code") == 0 for v in results.values()),
        "forbidden_hits": {k: v.get("forbidden_hits", []) for k, v in results.items() if v.get("forbidden_hits")},
    }
    write_json(pack / "reports" / "compile.json", out)
    return out


def _lean_name(n: str) -> str:
    return n[6:] if n.startswith("_root_.") else n


def _local_body(path: Path) -> tuple[list[str], str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    imports = []
    body = []
    in_header = True
    for line in lines:
        s = line.strip()
        if in_header and s == "module":
            continue
        if in_header and s == "":
            continue
        if in_header and s.startswith("public import "):
            imports.append("import " + s[len("public import "):].strip())
            continue
        if in_header and s.startswith("import "):
            imports.append(s)
            continue
        in_header = False
        body.append(line)
    return imports, "\n".join(body)


def cmd_check_types(pack: Path) -> dict:
    m = pack_manifest(pack)
    units = units_data(pack, m)
    all_lean = lean_path(pack, m.get("all_lean", "proof_loop/lean/All.lean"))
    if not all_lean.exists():
        raise SystemExit(f"all_lean not found: {all_lean}")
    src_import = m.get("source_import")
    if not src_import:
        raise SystemExit("manifest missing source_import")
    pairs = []
    skipped = []
    for u in units:
        s = u.get("full_name")
        l = u.get("local_name")
        if not s or not l:
            skipped.append(u.get("id"))
            continue
        if "anonymous" in s:
            skipped.append(u.get("id"))
            continue
        pairs.append((u["id"], _lean_name(s), _lean_name(l)))
    pair_lean = ",\n    ".join(f"(`{s}, `{l})" for _, s, l in pairs)
    # Build a temporary Lake project. This makes pack-local Lean module imports
    # resolvable, instead of flattening the body of all_lean.
    project, lean_root, all_module = _prepare_lake_project(pack, m)
    checker = f"""import Lean
import {src_import}
import {all_module}

open Lean Meta

#eval show MetaM Unit from do
  let env ← getEnv
  let pairs : List (Name × Name) := [
    {pair_lean}
  ]
  let mut bad : List (String × String) := []
  for (s, l) in pairs do
    let some cs := env.find? s | throwError "missing source constant: {{s}}"
    let some cl := env.find? l | throwError "missing local constant: {{l}}"
    let ok ← withTransparency .all <| isDefEq cs.type cl.type
    if !ok then
      bad := bad ++ [("{{s}}", "{{l}}")]
      logInfo m!"TYPE_MISMATCH: {{s}} vs {{l}}"
    else
      logInfo m!"TYPE_OK: {{s}} vs {{l}}"
  if !bad.isEmpty then
    throwError "type mismatches: {{bad}}"
  logInfo m!"TYPE_CHECK_OK: {{pairs.length}} pairs, skipped={len(skipped)}"
"""
    cpath = project / "Check.lean"
    cpath.write_text(checker, encoding="utf-8")
    lake = m.get("lake") or "lake"
    proc = subprocess.run(
        [lake, "build", "Check.lean"], cwd=project, capture_output=True,
        text=True, encoding="utf-8", errors="replace"
    )
    r = {
        "file": str(cpath),
        "command": f"{lake} build Check.lean",
        "cwd": str(project),
        "exit_code": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }
    out = {
        "pairs": [{"id": i, "source": s, "local": l} for i, s, l in pairs],
        "skipped": skipped,
        "file": str(cpath),
        "lake_project": str(project),
        "runs": [r],
        "all_exit_zero": r["exit_code"] == 0,
    }
    write_json(pack / "reports" / "type_check.json", out)
    print(json.dumps({"pairs": len(pairs), "skipped": skipped, "exit": r["exit_code"]}, ensure_ascii=True, indent=2))
    return out


def cmd_check_types_names(pack: Path, specs: list[str]) -> dict:
    """Compare source/local declaration types for an explicit name list."""
    m = pack_manifest(pack)
    all_lean = lean_path(pack, m.get("all_lean", "proof_loop/lean/All.lean"))
    if not all_lean.exists():
        raise SystemExit(f"all_lean not found: {all_lean}")
    src_import = m.get("source_import")
    if not src_import:
        raise SystemExit("manifest missing source_import")
    pairs = []
    for i, spec in enumerate(specs, 1):
        if "=" not in spec:
            raise SystemExit(f"bad pair (want source=local): {spec!r}")
        s, l = [x.strip() for x in spec.split("=", 1)]
        if not s or not l:
            raise SystemExit(f"bad pair (want source=local): {spec!r}")
        pairs.append((f"P{i:03d}", _lean_name(s), _lean_name(l)))
    if not pairs:
        raise SystemExit("need at least one --pairs source=local entry")
    pair_lean = ",\n    ".join(f"(`{s}, `{l})" for _, s, l in pairs)
    project, lean_root, all_module = _prepare_lake_project(pack, m)
    checker = f"""import Lean
import {src_import}
import {all_module}

open Lean Meta

#eval show MetaM Unit from do
  let env ← getEnv
  let pairs : List (Name × Name) := [
    {pair_lean}
  ]
  let mut bad : List (String × String) := []
  for (s, l) in pairs do
    let some cs := env.find? s | throwError "missing source constant: {{s}}"
    let some cl := env.find? l | throwError "missing local constant: {{l}}"
    let ok ← withTransparency .all <| isDefEq cs.type cl.type
    if !ok then
      bad := bad ++ [("{{s}}", "{{l}}")]
      logInfo m!"TYPE_MISMATCH: {{s}} vs {{l}}"
    else
      logInfo m!"TYPE_OK: {{s}} vs {{l}}"
  if !bad.isEmpty then throwError "type mismatches: {{bad}}"
  logInfo m!"TYPE_CHECK_OK: {{pairs.length}} pairs"
"""
    cpath = project / "Check.lean"
    cpath.write_text(checker, encoding="utf-8")
    lake = m.get("lake") or "lake"
    proc = subprocess.run(
        [lake, "build", "Check.lean"], cwd=project, capture_output=True,
        text=True, encoding="utf-8", errors="replace"
    )
    r = {
        "file": str(cpath), "command": f"{lake} build Check.lean",
        "cwd": str(project), "exit_code": proc.returncode,
        "stdout": proc.stdout, "stderr": proc.stderr,
    }
    out = {
        "pairs": [{"id": i, "source": s, "local": l} for i, s, l in pairs],
        "file": str(cpath), "lake_project": str(project), "runs": [r],
        "all_exit_zero": r["exit_code"] == 0,
    }
    write_json(pack / "reports" / "type_check_names.json", out)
    print(json.dumps({"pairs": len(pairs), "exit": r["exit_code"]}, ensure_ascii=True, indent=2))
    return out


def cmd_render(pack: Path) -> dict:
    m = pack_manifest(pack)
    units = units_data(pack, m)
    units_dir = pack / "units"
    proof_dir = pack / "proof_loop" / "proof_nl"
    units_dir.mkdir(parents=True, exist_ok=True)
    proof_dir.mkdir(parents=True, exist_ok=True)
    for u in units:
        uid = u["id"]
        title = u.get("title_nl", u.get("source_name", uid))
        ctx = "\n".join("- " + x for x in u.get("context_nl_items", []))
        units_dir.joinpath(f"{uid}.md").write_text(
            f"# {uid} · {title}\n\n## 陈述\n\n{u.get('statement_nl', '')}\n\n"
            f"## 上下文\n\n{ctx}\n\n## 中文数学证明（MNL）\n\n{u.get('proof_nl', '')}\n",
            encoding="utf-8",
        )
        proof_dir.joinpath(f"{uid}.md").write_text(
            f"# {uid} · {title}\n\n## 陈述\n\n{u.get('statement_nl', '')}\n\n"
            f"## 中文数学证明（MNL）\n\n{u.get('proof_nl', '')}\n",
            encoding="utf-8",
        )
    write_json(pack / "full_statement_inventory.json", {
        "module": m.get("module"), "nodes": units
    })
    md = ["# full statement inventory", "", f"module: `{m.get('module', '')}`", "",
          "| ID | source name | kind | line | statement |", "|---|---|---|---|---|"]
    for u in units:
        md.append(
            f"| {u['id']} | `{u.get('source_name', '')}` | {u.get('kind', '')} | "
            f"{u.get('line', '')} | {str(u.get('statement_nl', '')).replace('|', '\\|')} |"
        )
    (pack / "full_statement_inventory.md").write_text("\n".join(md), encoding="utf-8")
    write_json(pack / "reports" / "render.json", {"units": len(units), "ok": True})
    print(f"rendered {len(units)} units")
    return {"units": len(units), "ok": True}


def _write_inventory(pack: Path, m: dict, units: list[dict]) -> None:
    write_json(pack / "full_statement_inventory.json", {
        "module": m.get("module"), "nodes": units
    })
    md = ["# full statement inventory", "", f"module: `{m.get('module', '')}`", "",
          "| ID | source name | kind | line | statement |", "|---|---|---|---|---|"]
    for u in units:
        md.append(
            f"| {u['id']} | `{u.get('source_name', '')}` | {u.get('kind', '')} | "
            f"{u.get('line', '')} | {str(u.get('statement_nl', '')).replace('|', '\\|')} |"
        )
    (pack / "full_statement_inventory.md").write_text("\n".join(md), encoding="utf-8")


def cmd_inventory(pack: Path) -> dict:
    m = pack_manifest(pack)
    units = units_data(pack, m)
    _write_inventory(pack, m, units)
    print(f"wrote inventory for {len(units)} units")
    return {"units": len(units)}


def cmd_outline(pack: Path) -> dict:
    m = pack_manifest(pack)
    units = units_data(pack, m)
    sections: dict[str, list[dict]] = {}
    for u in units:
        key = u.get("section") or u.get("section_title") or "All units"
        sections.setdefault(key, []).append(u)
    arch = {
        "module": m.get("module"),
        "sections": [
            {"id": f"S{i+1}", "title": title, "units": [u["id"] for u in us]}
            for i, (title, us) in enumerate(sections.items())
        ],
    }
    write_json(pack / "architecture.json", arch)
    md = ["# architecture", "", f"module: `{m.get('module', '')}`", ""]
    for sec in arch["sections"]:
        md.append(f"## {sec['id']} · {sec['title']}")
        for uid in sec["units"]:
            u = next(x for x in units if x["id"] == uid)
            md.append(f"- {uid} `{u.get('source_name', '')}` — {u.get('role', '')}")
    (pack / "architecture.md").write_text("\n".join(md), encoding="utf-8")
    print(f"wrote outline with {len(arch['sections'])} sections")
    return arch


def cmd_preview(pack: Path) -> dict:
    m = pack_manifest(pack)
    units = units_data(pack, m)
    workspace = Path(__file__).resolve().parents[1]
    katex_src = workspace / ".tmp-katex" / "package"
    assets = pack / "assets" / "katex"
    if katex_src.exists():
        assets.mkdir(parents=True, exist_ok=True)
        for src, dst in [
            (katex_src / "dist" / "katex.min.css", assets / "katex.min.css"),
            (katex_src / "dist" / "katex.min.js", assets / "katex.min.js"),
            (katex_src / "dist" / "contrib" / "auto-render.min.js", assets / "auto-render.min.js"),
        ]:
            if src.exists():
                shutil.copy2(src, dst)
        if (katex_src / "dist" / "fonts").exists():
            shutil.copytree(katex_src / "dist" / "fonts", assets / "fonts", dirs_exist_ok=True)
    # Optional cross-links from explicit dependency fields.
    id_by_name = {}
    for u in units:
        for key in ("full_name", "source_name", "local_name", "id"):
            if u.get(key):
                id_by_name[str(u[key])] = u["id"]
    deps_of = {}
    for u in units:
        deps = []
        for key in ("direct_deps", "proof_deps", "type_deps"):
            for d in (u.get(key) or []):
                if d in id_by_name and id_by_name[d] != u["id"]:
                    deps.append(id_by_name[d])
        deps_of[u["id"]] = sorted(set(deps))
    # Lightweight derived links: scan proof/statement text for another unit's
    # local/source name. This is only a reader convenience, not a formal DAG.
    token_to_ids = {}
    for u in units:
        for key in ("local_name", "source_name"):
            val = u.get(key) or ""
            if val:
                token_to_ids.setdefault(val, set()).add(u["id"])
                token_to_ids.setdefault(val.split(".")[-1], set()).add(u["id"])
    for u in units:
        text = (u.get("proof_script") or "") + "\n" + (u.get("statement_formal") or "")
        for token, ids in token_to_ids.items():
            if len(token) < 3:
                continue
            if re.search(r"(?<![A-Za-z0-9_])" + re.escape(token) + r"(?![A-Za-z0-9_])", text):
                for other in ids:
                    if other != u["id"]:
                        deps_of[u["id"]].append(other)
        deps_of[u["id"]] = sorted(set(deps_of[u["id"]]))

    def esc(x):
        return html.escape(str(x))

    def sentence_breaks(x: str) -> str:
        parts = re.split(r"(\$\$[^$]*\$\$|\$[^$]*\$)", x)
        for i in range(0, len(parts), 2):
            parts[i] = parts[i].replace("。", "。<br>")
        return "".join(parts)

    def pre(x):
        return "<pre>" + esc(x) + "</pre>"

    module = esc(m.get("module", ""))
    parts = [f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{module} · beta reader</title>
<link rel="stylesheet" href="assets/katex/katex.min.css">
<style>
body{{margin:0;background:#f7f8fb;color:#1f2937;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC","Microsoft YaHei",sans-serif;line-height:1.7}}
.wrap{{max-width:1080px;margin:0 auto;padding:30px 20px 90px}}h1{{font-size:26px;margin:0 0 4px}}h2{{margin:30px 0 12px;font-size:20px;border-bottom:2px solid #e5e7eb;padding-bottom:5px}}h3{{font-size:17px;margin:22px 0 8px}}
.sub{{color:#64748b;margin:0 0 18px}}.card{{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:16px 18px;margin:14px 0;box-shadow:0 1px 2px rgba(0,0,0,.03)}}
.card h4{{margin:0 0 3px;font-size:16px}}.meta{{color:#64748b;font-size:12px;margin:2px 0 10px}}.badge{{display:inline-block;background:#eff6ff;color:#2563eb;border-radius:999px;padding:1px 8px;font-size:11px;margin-left:6px}}
label{{display:block;font-weight:600;font-size:13px;margin:12px 0 3px;color:#334155}}pre{{background:#0f172a;color:#e2e8f0;border-radius:8px;padding:10px 12px;overflow:auto;font-size:13px;white-space:pre-wrap;word-break:break-word}}
.ctx{{margin:4px 0 8px 16px;padding:0}}.ctx li{{margin:2px 0;font-size:13px}}details{{border:1px dashed #e5e7eb;border-radius:9px;padding:8px 12px;margin-top:8px}}summary{{cursor:pointer;color:#2563eb;font-size:13px}}
.toc a{{color:#2563eb;text-decoration:none}}.toc a:hover{{text-decoration:underline}}.note{{background:#fff7ed;border:1px solid #fed7aa;border-radius:9px;padding:10px 14px;color:#7c2d12;font-size:13px}}
.back{{background:#fff;border:1px solid #cbd5e1;border-radius:8px;padding:5px 10px;color:#2563eb;cursor:pointer;font-size:13px;margin-bottom:10px}}
#selection-bar{{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);background:#111827;color:#f9fafb;padding:6px 10px;border-radius:8px;font-size:12px;display:none;max-width:90vw;z-index:999}}
#selection-bar code{{color:#93c5fd}}
</style></head><body><div class="wrap">
<button type="button" class="back" onclick="if (history.length > 1) history.back(); else location.href='/plugins/echo/beta.html'">← 返回上一页</button>
<h1>{module}</h1><p class="sub">beta reader · {len(units)} units · MNL / KaTeX</p>
<div class="note">框选任意正文，底部会显示可用的稳定 anchor；当前只记录 anchor，不发送请求。</div>"""]
    for u in units:
        uid = u["id"]
        title = u.get("title_nl", u.get("source_name", uid))
        parts.append(f'<div class="card" id="{esc(uid)}" data-anchor="{esc(m.get("module", ""))}::{esc(uid)}">')
        parts.append(f'<h4>{esc(uid)} · {esc(title)}<span class="badge">{esc(u.get("role", ""))}</span></h4>')
        parts.append(f'<div class="meta">source: {esc(u.get("source_name", ""))} · L{esc(u.get("line", ""))} · local: {esc(u.get("local_name", ""))}</div>')
        parts.append('<label>Context</label><ul class="ctx">')
        for item in u.get("context_nl_items", []):
            parts.append(f"<li>{esc(item)}</li>")
        parts.append("</ul>")
        parts.append(f'<label>Statement (中文)</label><div data-anchor="{esc(m.get("module", ""))}::{esc(uid)}::statement"><p>{sentence_breaks(esc(u.get("statement_nl", "")))}</p></div>')
        parts.append('<label>Formal anchor</label>' + pre(u.get("statement_formal", "")))
        parts.append(f'<label>Proof (中文)</label><div data-anchor="{esc(m.get("module", ""))}::{esc(uid)}::proof"><p>{sentence_breaks(esc(u.get("proof_nl", "")))}</p></div>')
        if u.get("proof_script"):
            parts.append('<details><summary>Lean proof excerpt</summary>' + pre(u.get("proof_script", "")) + "</details>")
        if deps_of.get(uid):
            parts.append('<label>Related units</label><p>' + ", ".join(f'<a href="#{d}">{d}</a>' for d in deps_of[uid]) + "</p>")
        parts.append("</div>")
    parts.append("""<div id="selection-bar">anchor: <code id="selection-anchor"></code></div>
<script>
function updateSelectionAnchor() {
  const sel = window.getSelection();
  if (!sel || sel.isCollapsed || !sel.toString().trim()) return;
  const node = sel.anchorNode;
  const el = node && node.nodeType === 1 ? node : node && node.parentElement;
  const anchor = el && el.closest ? el.closest('[data-anchor]') : null;
  document.getElementById('selection-anchor').textContent = anchor ? anchor.dataset.anchor : 'unknown';
  document.getElementById('selection-bar').style.display = 'block';
}
document.addEventListener('mouseup', updateSelectionAnchor);
</script>
<script src="assets/katex/katex.min.js"></script>
<script src="assets/katex/auto-render.min.js"></script>
<script>
if (window.renderMathInElement) renderMathInElement(document.body, {
  delimiters: [{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false},
    {left:'\\\\(',right:'\\\\)',display:false},{left:'\\\\[',right:'\\\\]',display:true}],
  ignoredTags: ['script','noscript','style','textarea','pre','code'],
  throwOnError: false
});
</script></div></body></html>""")
    out = pack / "preview.html"
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote {out} ({len(units)} units)")
    return {"units": len(units), "preview": str(out)}


def cmd_audit(pack: Path) -> dict:
    m = pack_manifest(pack)
    # Independent recomputation: do not read previous reports.
    cov = cmd_coverage(pack)
    lint = cmd_lint(pack)
    comp = cmd_compile(pack)
    typ = cmd_check_types(pack)
    units = units_data(pack, m)
    reader_issues = []
    for u in units:
        for field in ("title_nl", "statement_nl", "proof_nl"):
            text = str(u.get(field, ""))
            for pat in FORBIDDEN_READER:
                if re.search(pat, text):
                    reader_issues.append({"id": u.get("id"), "field": field, "pattern": pat})
        for item in u.get("context_nl_items", []):
            for pat in FORBIDDEN_READER:
                if re.search(pat, str(item)):
                    reader_issues.append({"id": u.get("id"), "field": "context_nl_items", "pattern": pat})
    missing = []
    for rel in ("full_statement_inventory.json", "full_statement_inventory.md"):
        if not (pack / rel).exists():
            missing.append(rel)
    out = {
        "module": m.get("module"),
        "coverage_ok": cov["coverage_ok"],
        "lint_ok": lint["ok"],
        "lint_errors": lint["errors"],
        "unit_count": len(units),
        "compile_all_exit_zero": comp["all_exit_zero"],
        "compile_forbidden_hits": comp.get("forbidden_hits", {}),
        "type_check_all_exit_zero": typ["all_exit_zero"],
        "type_pairs": len(typ["pairs"]),
        "type_skipped": typ["skipped"],
        "reader_issues": reader_issues,
        "missing_artifacts": missing,
    }
    out["reader_scan_mode"] = "warning"
    out["all_checks_ok"] = (
        out["coverage_ok"] and out["lint_ok"] and out["compile_all_exit_zero"]
        and not out["compile_forbidden_hits"]
        and out["type_check_all_exit_zero"]
    )
    write_json(pack / "reports" / "audit.json", out)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Generic beta-pack CLI")
    ap.add_argument("command", choices=["coverage", "scaffold", "lint", "compile", "check-types", "check-types-names", "inventory", "outline", "render", "preview", "audit"])
    ap.add_argument("pack", type=Path)
    ap.add_argument("--force", action="store_true", help="scaffold: overwrite an existing units.json")
    ap.add_argument("--pairs", default="", help="check-types-names: comma/newline separated source=local pairs")
    ap.add_argument("--pairs-file", default="", help="check-types-names: read source=local pairs from file")
    args = ap.parse_args()
    pack = args.pack.resolve()
    if args.command == "coverage":
        r = cmd_coverage(pack)
        if not r["coverage_ok"]:
            raise SystemExit(1)
    elif args.command == "scaffold":
        cmd_scaffold(pack, force=args.force)
    elif args.command == "lint":
        r = cmd_lint(pack)
        if not r["ok"]:
            raise SystemExit(1)
    elif args.command == "compile":
        r = cmd_compile(pack)
        if not r["all_exit_zero"]:
            raise SystemExit(1)
    elif args.command == "check-types":
        r = cmd_check_types(pack)
        if not r["all_exit_zero"]:
            raise SystemExit(1)
    elif args.command == "check-types-names":
        specs = [x.strip() for x in re.split(r"[,\n;]+", args.pairs) if x.strip()]
        if args.pairs_file:
            specs += [x.strip() for x in Path(args.pairs_file).read_text(encoding="utf-8").splitlines() if x.strip()]
        r = cmd_check_types_names(pack, specs)
        if not r["all_exit_zero"]:
            raise SystemExit(1)
    elif args.command == "inventory":
        cmd_inventory(pack)
    elif args.command == "outline":
        cmd_outline(pack)
    elif args.command == "render":
        cmd_render(pack)
    elif args.command == "preview":
        cmd_preview(pack)
    elif args.command == "audit":
        r = cmd_audit(pack)
        if not r["all_checks_ok"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
