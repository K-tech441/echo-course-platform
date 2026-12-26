# Beta CLI

`tools/beta_pipeline.py` is a generic beta-pack CLI. It contains no module-specific unit content.

## Pack layout

A pack directory contains:

```text
manifest.json
units.json
proof_loop/lean/*.lean
```

`manifest.json`:

```json
{
  "module": "Mathlib.MeasureTheory.Measure.Trim",
  "source": "D:\\lean\\munkres_lean\\.lake\\packages\\mathlib\\Mathlib\\MeasureTheory\\Measure\\Trim.lean",
  "lean_project": "D:\\lean\\munkres_lean",
  "lake": "D:\\lean\\elan\\bin\\lake.exe",
  "source_import": "Mathlib.MeasureTheory.Measure.Trim",
  "all_lean": "proof_loop/lean/All.lean",
  "lean_files": ["proof_loop/lean/All.lean"],
  "units": "units.json"
}
```

`units.json`:

```json
{
  "units": [
    {
      "id": "U001",
      "source_name": "Measure.trim",
      "full_name": "MeasureTheory.Measure.trim",
      "local_name": "BetaTrim.measureTrim",
      "kind": "def",
      "line": 36,
      "statement_nl": "...",
      "statement_formal": "...",
      "context_nl_items": ["..."],
      "role": "math_core",
      "proof_nl": "...",
      "proof_script": "...",
      "lean_file": "proof_loop/lean/All.lean",
      "lean_name": "BetaTrim.measureTrim"
    }
  ]
}
```

`units.json` is the content data. The CLI does not contain module-specific statements, proofs, or unit tables.

## Commands

```text
python tools/beta_pipeline.py coverage <pack>
python tools/beta_pipeline.py scaffold <pack> [--force]
python tools/beta_pipeline.py lint <pack>
python tools/beta_pipeline.py compile <pack>
python tools/beta_pipeline.py check-types <pack>
python tools/beta_pipeline.py check-types-names <pack> --pairs "Source=Local,..."
python tools/beta_pipeline.py inventory <pack>
python tools/beta_pipeline.py outline <pack>
python tools/beta_pipeline.py render <pack>
python tools/beta_pipeline.py preview <pack>
python tools/beta_pipeline.py audit <pack>
```

Echo adapter:

```text
python tools/beta_to_echo.py <pack>
```

It writes `echo/base.json`, `echo/teach.json`, `echo/lecture.json`, and
`echo/lecture.html` (using Echo's semantic HTML + local KaTeX renderer).

- `coverage`: ask Lean for the source module's `ModuleData.constNames`, filter automatic/internal declarations, and compare fully qualified names against `units.full_name` (including `generated` parent mapping).
- `scaffold`: ask the Lean environment for `full_name`, `kind`, source line and pretty-printed type, write a `units.json` skeleton, attach ctor/rec/projection/syntax generated names to their parent unit's `generated`, and write an `All.lean` comment skeleton (or `All.scaffold.lean` when one exists).
- `lint`: check required unit fields, duplicate ids/full names, empty `context_nl_items` (warning), and empty theorem/lemma/instance proofs.
- `compile`: prepare the same temporary Lake project, run `lake build <file>` for every `lean_files` entry, and write fresh exit codes. Local module imports are resolved by Lake.
- `check-types`: build a Lean checker from `full_name`/`local_name` pairs, use a temporary Lake project to import source + local modules, compare declaration types with `Lean.Meta.isDefEq`; write `reports/type_check.json`.
- `check-types-names`: same `isDefEq` check, but takes explicit `Source=Local` pairs; useful before `units.json` is complete. Writes `reports/type_check_names.json`.
- `inventory`: write `full_statement_inventory.json` / `.md` from `units.json`.
- `outline`: group units by their `section` field and write `architecture.json` / `.md`.
- `render`: generate `full_statement_inventory.json`, `full_statement_inventory.md`, `units/U*.md`, and `proof_loop/proof_nl/U*.md` from `units.json`.
- `preview`: generate `preview.html` with local KaTeX, cards, stable `data-anchor` attributes, optional related-unit links, and a selection-anchor status bar.

## Reader entry

The DSH plugin exposes the course at `/plugins/echo/` and the module catalog at
`/plugins/echo/beta.html`:

```text
preview (cards)      /plugins/echo/beta/<pack>/preview.html
Echo lecture         /plugins/echo/beta/<pack>/echo/lecture.html
unit lesson          /plugins/echo/lesson.html?source=beta&pack=<pack>&unit=U001
```

`/plugins/echo/` is the course page (`course.html`); `/plugins/echo/beta.html`
is the module catalog. Legacy
`viewer/index.html` and the old `status/plan/frontier/render` web routes have
been retired.

Build the distributable bundle with:

```text
python tools/package_beta_reader.py
```

It writes `dist/beta-reader.zip`; the archive includes the DSH plugin, the
three beta packs, reader tools, catalog/roadmap, and `INSTALL.md`.
- `audit`: re-run `coverage`, `lint`, `compile`, and `check-types`; scan reader fields; write `reports/audit.json`. It does not trust cached reports. `lint_ok` is part of `all_checks_ok`.

`compile` also scans each Lean file for `sorry`, `admit`, `native_decide`, and top-level `axiom`; hits are recorded in `reports/compile.json` and make audit fail.

## Type comparison caveat

`check-types` compares **formal declaration types**, not MNL statements. Local declarations may use a local definition such as `measureTrim`; `isDefEq` with `TransparencyMode.all` checks whether the local type is definitionally equal to the source type. The CLI does not by itself prove that `statement_nl` or `proof_nl` is faithful; those remain human-audited MNL artifacts.

## Minimal workflow

```text
1. author manifest.json + units.json + Lean proof files
2. python tools/beta_pipeline.py render <pack>
3. python tools/beta_pipeline.py audit <pack>
4. inspect reports/audit.json
```

## Current limitations

- `check-types` creates a temporary Lake project under `reports/lake_check/`, copies the pack's Lean source tree, and builds `Check.lean` with `lake build`; pack-local module imports are resolved by this project. It copies the main project's `lean-toolchain`, uses a `path` requirement to Mathlib, and reuses the main project's `.lake/packages` through a directory junction.
- `check-types` compares formal declaration types via `isDefEq`; it does not verify MNL fidelity or `statement_nl`.
- The reader scan is a conservative regex blacklist and is reported as a **warning** (`reader_scan_mode: "warning"`); it does not make `all_checks_ok` fail. It is a style/leak lint, not a semantic or hallucination check.
- `coverage` now asks Lean for the source module's `ModuleData.constNames`, filters automatic/internal declarations with `isAutoDeclOrPrivate_Internal`, and compares fully qualified names against `units.full_name`; it is no longer a line-oriented regex scan.
- The CLI does not automatically run `#print axioms`; `compile` scans for `sorry`/`admit`/`native_decide`/`axiom` but does not produce an axiom dependency proof by itself.

## Promotion gate (beta)

The current beta gate is:

```text
generic CLI
+ content in manifest/units data files, not Python tables
+ independent coverage recomputation
+ Lean formal declaration type comparison
+ independent compile/audit
+ at least one additional independent module, any size
+ reader scan is warning only
+ manual MNL spot-check
```

This is satisfied by `beta-trim` + the independent
`beta-outermeasure` run. MNL semantic verification remains follow-up work; a local-import split probe also passed `check-types` using the temporary Lake project.
