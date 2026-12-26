"""Echo CLI（M0）。

用法（在仓库根）：
    python -m echo.cli docs
    python -m echo.cli probe --seeds IsCompact,Continuous,Set.Finite.subset --depth 2 --pack spike
    python -m echo.cli check --pack spike
    python -m echo.cli gate  --pack spike
    python -m echo.cli render --pack spike
    python -m echo.cli docdebt --pack spike
    python -m echo.cli status --pack spike
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import base_append as base_append_mod, base_os as base_os_mod, brief as brief_mod, boundaries as boundaries_mod, branch_check as branch_check_mod, build, checks, concepts as concepts_mod, config, course as course_mod, coverage, decl_index as decl_index_mod, docs, downstream, frontier, gen, goal, ilean, layers as layers_mod, lecture_audit as lecture_audit_mod, lecture_html as lecture_html_mod, lecture_merge as lecture_merge_mod, lecture_tex as lecture_tex_mod, lessons as lessons_mod, module_graph as module_graph_mod, module_lecture as module_lecture_mod, note_check as note_check_mod, pipeline as pipeline_mod, plan as plan_mod, plan_v2 as plan_v2_mod, plan_v3 as plan_v3_mod, probe, promote as promote_mod, render, segment as segment_mod, segment_graph as segment_graph_mod, sigranges, source as source_mod, spec as spec_mod, teach as teach_mod, teach_check as teach_check_mod, unit_order as unit_order_mod


def cmd_docs(args) -> int:
    idx = docs.build_docs_index()
    p = docs.save_docs_index(idx)
    print(json.dumps({k: len(v) for k, v in idx.items()}, ensure_ascii=False))
    print(f"written: {p}")
    return 0


def cmd_note_check(args) -> int:
    note = json.loads(Path(args.file).read_text(encoding="utf-8"))
    r = note_check_mod.check(note)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["ok"] else 1


def cmd_decl_index(args) -> int:
    d = decl_index_mod.build(args.pack)
    errs = decl_index_mod.validate(d)
    if args.out:
        p = Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        p = decl_index_mod.save(args.pack)
    print(f"decls={d['decl_count']} generated={d['generated_count']} refs={d['ref_count']} errors={len(errs)}")
    for e in errs[:10]:
        print("  -", e)
    print(f"written: {p}")
    return 0 if not errs else 1


def cmd_probe(args) -> int:
    seeds = [s.strip() for s in (args.seeds or "").split(",") if s.strip()]
    if not seeds and getattr(args, "from_branch", False):
        seeds = goal.branch_targets(args.pack)
        if not seeds:
            print(f"branch 没有 targets：{config.pack_dir(args.pack) / 'branch.json'}")
            return 1
    if not seeds:
        print("需要 --seeds 或 --from-branch")
        return 1
    depth = args.depth
    if depth is None:
        if getattr(args, "from_branch", False):
            from . import branch_spec
            raw = (branch_spec.load(args.pack).get("meta") or {}).get("depth", "D2")
        else:
            raw = "D2"
        depth = {"D1": 1, "D2": 2, "D3": 3}.get(raw, raw if isinstance(raw, int) else 2)
    d = probe.run_probe(seeds, depth=depth, max_nodes=args.max_nodes)
    atoms = build.build_atoms(args.pack, d)
    p = build.save_atoms(args.pack, atoms)
    print(f"nodes={len(atoms['atoms'])} edges={len(atoms['edges'])} elapsed={d.get('elapsed_s')}s "
          f"capped={atoms['probe'].get('capped')}")
    print(f"written: {p}")
    return 0


def cmd_goal(args) -> int:
    source = args.source
    all_selected: list[str] = []

    def resolve(decls):
        details = goal.resolve_details(decls)
        kept = [(n, m) for n, m in details if m]
        if args.module_prefix:
            in_scope = [(n, m) for n, m in kept if m.startswith(args.module_prefix)]
            dropped = [n for n, m in kept if not m.startswith(args.module_prefix)]
        else:
            in_scope, dropped = kept, []
        unresolved = [n for n, m in details if not m]
        return [n for n, _ in in_scope], unresolved, dropped

    if args.targets:
        decls = [x.strip() for x in args.targets.split(",") if x.strip()]
        resolved, unresolved, dropped = resolve(decls)
        src = {"kind": "manual-list", "targets": decls}
        title = "手动目标集"
    elif args.target:
        resolved, unresolved, dropped = resolve([args.target])
        src = {"kind": "manual", "target": args.target}
        title = f"目标：{args.target}"
    elif source in ("undergrad", "overview"):
        pool = goal.entries(source, section=args.section, group=args.group)
        decls = [e["decl"] for e in pool]
        resolved, unresolved, dropped = resolve(decls)
        src = {"kind": source, "section": args.section, "group": args.group}
        title = f"{source}: {args.section or args.group or '(all)'}"
    elif source == "area":
        if not args.area:
            print("--from area 需要 --area MeasureTheory")
            return 1
        if getattr(args, "all_modules", False):
            from . import imports
            all_selected = imports.modules_under_prefix(f"Mathlib.{args.area}")
            resolved, unresolved, dropped = [], [], []
        elif args.modules:
            mods = [x.strip() for x in args.modules.split(",") if x.strip()]
            resolved, unresolved = goal.module_targets(mods, max_targets=args.max_targets)
        else:
            resolved, unresolved = goal.area_targets(args.area, max_targets=args.max_targets)
        src = {"kind": "area", "area": args.area, "modules": args.modules}
        title = f"分支：Mathlib.{args.area}"
        dropped = []
    elif source == "module":
        if not args.modules:
            print("--from module 需要 --modules M1,M2")
            return 1
        mods = [x.strip() for x in args.modules.split(",") if x.strip()]
        targets, unresolved = goal.module_targets(mods, max_targets=args.max_targets)
        resolved, dropped = targets, []
        src = {"kind": "module", "modules": mods}
        title = f"模块：{', '.join(mods)}"
    elif source in ("1000", "100"):
        if not args.query:
            print("--from 1000/100 需要 --query")
            return 1
        if source == "1000":
            hits = goal.thousand_matches(args.query)
        else:
            idx = docs.load_docs_index()["hundred"]
            q = args.query.lower()
            hits = [e for e in idx if q in (e.get("title") or "").lower() or q in (e.get("id") or "").lower()]
        print(f"matches={len(hits)}")
        for e in hits[:10]:
            print(f"  {e.get('id')} | {e.get('title')} | decl={e.get('decl')}")
        hit = next((e for e in hits if e.get("decl")), None)
        if hit is None:
            print("命中条目没有 decl —— 按方案 §1.3 这是 book-first 信号（mathlib 未覆盖）。")
            return 2
        resolved, unresolved, dropped = resolve([hit["decl"]])
        src = {"kind": source, "id": hit.get("id"), "title": hit.get("title")}
        title = f"名定理：{hit.get('title')}"
    else:
        print(f"未知来源 {source}")
        return 1

    resolved = resolved[: args.max_targets]
    base_modules = [x.strip() for x in (args.base_modules or "").split(",") if x.strip()]
    sel_modules = [x.strip() for x in (args.modules or "").split(",") if x.strip()]
    if all_selected:
        sel_modules = all_selected
    if not sel_modules:
        details = goal.resolve_details(resolved)
        sel_modules = sorted({m for _, m in details if m})
    p = goal.write_branch(args.pack, resolved, args.depth, src, title=title,
                          base_modules=base_modules, area=args.area, modules=sel_modules)
    print(f"resolved={len(resolved)} unresolved={len(unresolved)} dropped_by_prefix={len(dropped)}")
    for x in resolved:
        print(f"  + {x}")
    for x in unresolved[:10]:
        print(f"  - {x}（环境里找不到：文档漂移或已改名）")
    for x in dropped[:10]:
        print(f"  · {x}（不在 --module-prefix 范围内）")
    print(f"written: {p}")
    return 0


def cmd_check(args) -> int:
    r = checks.check_pack(args.pack, verify_sig=not args.no_sig, write=getattr(args, "write", False))
    for uid, v in r["units"].items():
        line = " ".join(f"{k}:{x['status']}" for k, x in v.items())
        print(f"{uid}  {line}")
        for k, x in v.items():
            if x["status"] in ("fail", "pending"):
                for d in x["detail"][:6]:
                    print(f"   {k} {x['status']}: {d}")
    print(f"gate={'ok' if r['gate'] else 'FAIL'}")
    return 0 if r["gate"] else 1


def cmd_gate(args) -> int:
    r = checks.check_pack(args.pack, verify_sig=not args.no_sig, strict=args.strict,
                          write=getattr(args, "write", False))
    print(json.dumps({"pack": r["pack"], "gate": r["gate"], "strict": r.get("strict", False)}, ensure_ascii=False))
    return 0 if r["gate"] else 1


def cmd_downstream(args) -> int:
    r = downstream.update_pack(args.pack)
    print(f"files={r['files_scanned']}/{r['files_total']} elapsed={r['elapsed_s']}s")
    for x in r["top"][:10]:
        print(f"  {x['hosts']:5} hosts {x['modules']:5} modules  {x['fqn']}")
    print(f"written: {config.KNOWLEDGE / f'downstream-{args.pack}.json'}")
    return 0


def cmd_sigranges(args) -> int:
    atoms = build.load_atoms(args.pack)["atoms"]
    mods = sorted({a["module"] for a in atoms})
    covered = [m for m in mods if ilean.has_module(m)]
    missing = [m for m in mods if m not in covered]
    d = sigranges.run(covered)
    out = config.KNOWLEDGE / f"sig-ranges-{args.pack}.json"
    out.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"modules={len(covered)} archived={len(covered)} missing={len(missing)} "
          f"decls_with_sig={d.get('decls_with_sig')} errors={d.get('files_with_err')}")
    errs = d.get("parse_errors", [])
    for m in errs[:5]:
        print(f"  ! parse error: {m}")
    for m in missing[:10]:
        print(f"  - 归档缺模块，A/B 需走探针：{m}")
    print(f"written: {out}")
    return 0


def cmd_plan(args) -> int:
    p = plan_mod.build_plan(args.pack, mode=args.mode)
    s = p["stats"]
    mode = p.get("order_mode", "topic")
    if mode == "learn":
        print(f"mode=learn atoms={s['atoms']} content={s['content_atoms']} base={s['base_atoms']} "
              f"bundles={s['bundles']} modules={s['modules']} import_edges={s['import_edges']} "
              f"violations={s['violations']} import_violations={s['import_violations']} cycles={s['cycles']}")
    elif mode == "import":
        print(f"mode=import atoms={s['atoms']} content={s['content_atoms']} base={s['base_atoms']} "
              f"modules={s['modules']} import_edges={s['import_edges']} bundles={s['bundles']} "
              f"violations={s['violations']} cycles={s['cycles']} module_cycles={s['module_cycles']}")
    else:
        print(f"mode=topic atoms={s['atoms']} content={s['content_atoms']} base={s['base_atoms']} "
              f"chapters={s['chapters']} concepts={s['concepts']} max_bundle={s['max_bundle']} "
              f"topics={s['topic_assigned']}/{s['topic_assigned']+s['topic_fallback']} "
              f"edges={s['edges']} violations={s['violations']} cycles={s['cycles']}")
    atoms = {a["fqn"]: a for a in build.load_atoms(args.pack)["atoms"]}
    for i, n in enumerate(p["order"][: args.limit], start=1):
        a = atoms[n]
        debt = " [debt]" if a["doc_debt"] else ""
        print(f"  {i:3}. rank{a['rank']} {n}  ({a['module'].split('.')[-1]}){debt}")
    print(f"written: {p['path']}")
    return 0


def cmd_concepts(args) -> int:
    d = concepts_mod.build_concepts(args.pack)
    if args.out:
        from pathlib import Path
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"written: {p}")
    print(f"concepts={d['stats']['concepts']} blocks={d['stats']['blocks']} "
          f"atoms={d['stats']['atoms']} unmapped={d['stats']['unmapped_atoms']}")
    for c in d["concepts"][: args.limit]:
        print(f"  {c['label']} · {c['module'].split('.')[-1]} · atoms={len(c['atoms'])} blocks={len(c['blocks'])}")
    return 0


def cmd_plan_v2(args) -> int:
    d = plan_v2_mod.build_plan_v2(args.pack)
    if args.out:
        from pathlib import Path
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"written: {p}")
    s = d["stats"]
    print(f"mode=concept concepts={s['concepts']} atoms={s['atoms']} "
          f"concept_edges={s['concept_edges']} violations={s['violations']} unmapped={s['unmapped_atoms']}")
    for c in d["concepts"][: args.limit]:
        print(f"  {c['label']} · {', '.join(c['atoms'][:4])}")
    return 0 if s["violations"] == 0 else 1


def cmd_source(args) -> int:
    d = source_mod.parse_module(args.module)
    if args.out:
        from pathlib import Path
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"written: {p}")
    else:
        print(json.dumps(d, ensure_ascii=False, indent=1))
    return 0


def cmd_unit_order(args) -> int:
    d = unit_order_mod.build_unit_order(args.pack, annotate=args.annotate)
    s = d["stats"]
    print(f"pack={d['pack']} plan={d['plan_mode']} units={s['units']} "
          f"atoms={s['covered_atoms']}/{s['plan_atoms']} errors={len(d['errors'])} "
          f"order_violations={d['order_violations']}")
    for u in d["ordered_units"]:
        print(f"  {u['unit']} order={u['plan_order']} atoms={u['covered_atoms']} lessons={u['lesson_ids']}")
    for e in d["errors"]:
        print("  ERROR", e)
    return 0 if not d["errors"] and not d["order_violations"] else 1


def cmd_segment_brief(args) -> int:
    text = segment_mod.build_brief(args.module)
    if args.out:
        from pathlib import Path
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        print(f"written: {p}")
    else:
        print(text)
    return 0


def cmd_segment_check(args) -> int:
    r = segment_mod.validate(args.module, json.loads(Path(args.file).read_text(encoding="utf-8")),
                             require_lean=getattr(args, "require_lean", False))
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["ok"] else 1


def cmd_segment_graph(args) -> int:
    d = segment_graph_mod.build(args.pack)
    errs = segment_graph_mod.validate(d) + segment_graph_mod.validate_units(args.pack, d)
    if args.out:
        p = Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        p = segment_graph_mod.save(args.pack)
    print(f"nodes={d['node_count']} roles={d['role_counts']} errors={len(errs)}")
    for e in errs[:10]:
        print("  -", e)
    print(f"written: {p}")
    return 0 if not errs else 1


def cmd_boundaries(args) -> int:
    d = boundaries_mod.build_boundaries(args.module)
    if args.out:
        from pathlib import Path
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"written: {p}")
    print(f"{d['module']}: {d['stats']}")
    for b in d["boundaries"][: args.limit]:
        print(f"  L{b['line']:4} {b['kind']:12} {str(b['name'])[:40]:40} gap={b['gap']} signals={b['signals']}")
    return 0


def cmd_lessons(args) -> int:
    d = lessons_mod.build_lessons(args.pack)
    if args.out:
        from pathlib import Path
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"written: {p}")
    s = d["stats"]
    print(f"modules={s['modules']} lessons={s['lessons']} blocks={s['blocks']} atoms={s['atoms']} roles={s.get('roles')}")
    items = d["lessons"] if not getattr(args, "role", None) else [l for l in d["lessons"] if l.get("role") == args.role]
    for l in items[: args.limit]:
        print(f"  [{l.get('role')}] {l['module'].split('.')[-1]} :: {l['title']} · atoms={len(l['atoms'])} blocks={len(l['blocks'])}")
    return 0


def cmd_plan_v3(args) -> int:
    d = plan_v3_mod.build_plan_v3(args.pack, repair=getattr(args, "repair", False))
    if args.out:
        from pathlib import Path
        p = Path(args.out); p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"written: {p}")
    s = d["stats"]
    print(f"mode={d['mode']} modules={s['modules']} lessons={s['lessons']} atoms={s['atoms']} "
          f"lesson_edges={s['lesson_edges']} violations={s['violations']} cycles={s['cycles']}")
    for l in d["lessons"][: args.limit]:
        print(f"  {l['module'].split('.')[-1]} :: {l['title']} · atoms={len(l['atoms'])}")
    return 0 if s["violations"] == 0 and s["cycles"] == 0 else 1


def cmd_brief(args) -> int:
    try:
        b = brief_mod.build_brief(args.pack, unit=args.unit, atom=args.atom, concept=args.concept)
    except (FileNotFoundError, KeyError) as e:
        print(str(e))
        return 1
    text = json.dumps(b, ensure_ascii=False, indent=1) if args.json else brief_mod.to_markdown(b)
    if args.out:
        from pathlib import Path
        p = Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text + "\n", encoding="utf-8")
        print(f"written: {p}")
    else:
        print(text)
    return 0


def cmd_promote(args) -> int:
    r = promote_mod.promote(args.pack, args.unit, force=args.force)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["ok"] else 1


def cmd_spec(args) -> int:
    base = config.pack_dir(args.pack)
    if args.all:
        bad = 0
        for p in sorted((base / "units").glob("*.json")):
            u = json.loads(p.read_text(encoding="utf-8"))
            groups = spec_mod.validate(u.get("spec"))
            fails = {k: v for k, v in groups.items() if v}
            print(f"{u['unit']} {u['atom']}: " + ("ok" if not fails else f"fail {sorted(fails)}"))
            bad += bool(fails)
        return 0 if bad == 0 else 1
    if not args.unit:
        print("需要 --unit 或 --all")
        return 1
    p = base / "units" / f"{args.unit}.json"
    if not p.exists() and getattr(args, "draft", False):
        p = base / "drafts" / f"{args.unit}.json"
    if not p.exists():
        print(f"unit/draft 不存在：{p}")
        return 1
    u = json.loads(p.read_text(encoding="utf-8"))
    groups = spec_mod.validate(u.get("spec"))
    if args.json:
        print(json.dumps(groups, ensure_ascii=False, indent=1))
    else:
        for k in sorted(groups):
            if groups[k]:
                print(f"{k} fail")
                for x in groups[k]:
                    print("  - " + x)
            else:
                print(f"{k} ok")
    return 0 if not any(groups.values()) else 1


def cmd_gen(args) -> int:
    paths = gen.draft_units(args.pack, limit=args.limit, concept=args.concept)
    print(f"drafts={len(paths)}")
    for p in paths:
        print(f"  {p}")
    return 0


def cmd_frontier(args) -> int:
    if args.add:
        e = frontier.add(args.pack, args.add, args.reason)
        print(f"frontier += {e['atom']}  ({e['reason']})")
        return 0
    if args.add_module:
        n = frontier.add_module(args.pack, args.add_module, args.reason)
        print(f"frontier += {n} atoms from module {args.add_module}")
        return 0
    if args.remove:
        print("removed" if frontier.remove(args.pack, args.remove) else "not found")
        return 0
    if args.atoms:
        items = frontier.suggest(args.pack, limit=args.limit)
        print(f"pack={args.pack} 底部原子 {len(items)} 个（人工挑选）")
        for e in items:
            print(f"  rank{e['rank']}  {e['atom']}  [{e['module'].split('.')[-1]}]  debt={e['doc_debt']}")
        return 0
    groups = frontier.suggest_groups(args.pack)
    if args.filter == "base":
        groups = [g for g in groups if g["auto_base"]]
    elif args.filter == "content":
        groups = [g for g in groups if not g["auto_base"]]
    groups = groups[: args.limit]
    print(f"pack={args.pack} 底部按模块聚合 {len(groups)} 组（人工按组确认）")
    for g in groups:
        tag = "[base]" if g["auto_base"] else "[content]"
        print(f"  {tag} {g['module']}  leaves={g['leaves']}/{g['atoms_in_module']} "
              f"undergrad_hits={g['undergrad_hits']} debt={g['debt']}  e.g. {', '.join(g['sample'])}")
    return 0


def cmd_coverage(args) -> int:
    r = coverage.report(args.pack, args.source, args.section)
    print(f"pack={r['pack']} source={r['source']} section={r['section']} "
          f"covered={r['covered']}/{r['entries']}")
    for e in r["missing_list"][:15]:
        print(f"  - {e['concept']}  ({e['decl']})")
    return 0


def cmd_know(args) -> int:
    p = config.pack_dir(args.pack) / "branch.json"
    b = json.loads(p.read_text(encoding="utf-8"))
    known = set(b.setdefault("learner", {}).setdefault("known", []))
    if args.undo:
        known.discard(args.atom)
    else:
        known.add(args.atom)
    b["learner"]["known"] = sorted(known)
    p.write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{'removed' if args.undo else 'known'}: {args.atom} (total {len(known)})")
    return 0


def cmd_layers(args) -> int:
    r = layers_mod.layers(args.pack)
    print(f"pack={r['pack']} modules={r['modules']} layers={len(r['layers'])} cycles={r['module_cycles']}")
    for g in r["layers"]:
        names = ", ".join(m.split(".")[-2] + "." + m.split(".")[-1] for m in g["modules"][:5])
        print(f"  L{g['level']}: {len(g['modules'])} modules / {g['atoms']} atoms  e.g. {names}"
              + (f"  [!within_edges={g['within_edges']}]" if g["within_edges"] else ""))
    return 0


def cmd_render(args) -> int:
    for p in render.render_pack(args.pack):
        print(str(p))
    return 0


def cmd_docdebt(args) -> int:
    atoms = build.load_atoms(args.pack)["atoms"]
    debt = [a for a in atoms if a.get("doc_debt")]
    print(f"atoms={len(atoms)} doc_debt={len(debt)} ({len(debt)/max(len(atoms),1):.0%})")
    for a in sorted(debt, key=lambda x: (x["rank"], x["fqn"])):
        print(f"  rank{a['rank']} {a['fqn']}")
    return 0


def cmd_branch_check(args) -> int:
    r = branch_check_mod.check(args.pack)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["ok"] else 1


def cmd_pipeline(args) -> int:
    if args.refresh:
        r = pipeline_mod.refresh(args.pack)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    r = pipeline_mod.status(args.pack, with_gate=args.gate)
    for s in r["stages"]:
        print(f"{s['stage']:18} {s.get('state'):9} {s.get('age',''):8} {s.get('path','')}")
    print(f"lessons={r['lessons']}")
    print(f"plan-v3={r['plan_v3']}")
    print(f"units={r['units']} unit_errors={len(r['unit_errors'])} "
          f"order_violations={r['unit_order_violations']} annotated={r['unit_annotated']}")
    bc = r.get("branch_check") or {}
    print(f"branch_errors={len(bc.get('errors', []))} branch_warnings={len(bc.get('warnings', []))}")
    for w in bc.get("warnings", [])[:8]:
        print("  BRANCH WARN", w)
    if "gate" in r:
        print(f"gate={r['gate']}")
    ok = (not bc.get("errors") and not r["unit_errors"] and not r["unit_order_violations"]
          and r.get("gate", {}).get("ok", True))
    return 0 if ok else 1


def cmd_status(args) -> int:
    base = config.pack_dir(args.pack)
    units = sorted((base / "units").glob("*.json"))
    led = base / "ledger.json"
    print(f"pack={args.pack} units={len(units)} ledger={'yes' if led.exists() else 'no'}")
    for u in units:
        d = json.loads(u.read_text(encoding="utf-8"))
        v = d.get("verdict", {})
        bad = [f"{k}:{x['status']}" for k, x in v.items() if x["status"] in ("fail", "pending")]
        soft = [f"{k}:{x['status']}" for k, x in v.items() if x["status"] == "warn"]
        tail = " ".join(bad) if bad else ("ok" if not soft else "ok (" + " ".join(soft) + ")")
        print(f"  {d['unit']} {d['atom']} verdict={tail}")
    return 0


def cmd_course(args) -> int:
    p = course_mod.path(args.pack)
    d = course_mod.load(args.pack)
    if args.action == "init":
        if args.topic:
            d["goal"]["topic"] = args.topic
        if args.outcome:
            d["goal"]["outcome"] = args.outcome
        if args.depth:
            d["goal"]["depth"] = args.depth
        if args.background:
            d["background"] = [x.strip() for x in args.background.split(",") if x.strip()]
        if args.reference:
            d["reference"]["title"] = args.reference
        if args.range:
            d["reference"]["range"] = args.range
        if args.area:
            d["area"]["prefix"] = args.area
        d = course_mod.merge_branch(args.pack, d)
        course_mod.save(args.pack, d)
    errs = course_mod.validate(d)
    print(json.dumps({"course": str(p), "errors": errs, "schema_version": d.get("schema_version")},
                     ensure_ascii=False, indent=1))
    if args.action == "show":
        print(json.dumps(d, ensure_ascii=False, indent=1))
    return 0 if not errs else 1


def cmd_module_graph(args) -> int:
    d = module_graph_mod.build(args.pack)
    p = module_graph_mod.save(args.pack, d)
    errs = module_graph_mod.validate(d)
    print(json.dumps({"modules": len(d["modules"]), "edges": sum(len(v) for v in d["edges"].values()),
                      "order": d["order"], "cycles": d["cycles"], "errors": errs,
                      "written": str(p)}, ensure_ascii=False, indent=1))
    return 0 if not errs else 1


def cmd_module_lecture(args) -> int:
    if args.action == "init":
        if not args.module:
            print("--module 必填")
            return 1
        r = module_lecture_mod.init(args.pack, args.module, force=args.force)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    if args.action == "check":
        if not args.module:
            print("--module 必填")
            return 1
        errs = module_lecture_mod.check(args.pack, args.module)
        print(json.dumps({"module": args.module, "errors": errs}, ensure_ascii=False, indent=1))
        return 0 if not errs else 1
    print(json.dumps(module_lecture_mod.status(args.pack), ensure_ascii=False, indent=1))
    return 0


def cmd_teach(args) -> int:
    if args.action == "search":
        hits = teach_mod.search(args.pack, args.query, module=args.module, limit=args.limit)
        print(json.dumps(hits, ensure_ascii=False, indent=1))
        return 0
    if args.action == "record":
        p = teach_mod.record(args.pack, args.question, answer=args.answer or "",
                             module=args.module,
                             tags=[x.strip() for x in (args.tags or "").split(",") if x.strip()])
        print(f"written: {p}")
        return 0
    if args.action == "exercise":
        print(json.dumps(teach_mod.exercises(args.pack, module=args.module),
                         ensure_ascii=False, indent=1))
        return 0
    print(json.dumps(teach_mod.status(args.pack), ensure_ascii=False, indent=1))
    return 0


def cmd_draft_map(args) -> int:
    r = lecture_audit_mod.draft_map(args.draft, args.base)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


def cmd_range_coverage(args) -> int:
    draft = args.draft
    if not draft:
        if not args.module:
            print("需要 --draft 或 --module")
            return 1
        draft = module_lecture_mod.module_dir(args.pack, args.module) / "draft.md"
    r = lecture_audit_mod.range_coverage(draft, args.module)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


def cmd_provenance(args) -> int:
    print(json.dumps(lecture_audit_mod.provenance(args.base), ensure_ascii=False, indent=1))
    return 0


def cmd_teach_check(args) -> int:
    print(json.dumps(teach_check_mod.check(args.teach, args.base), ensure_ascii=False, indent=1))
    return 0


def cmd_base_append(args) -> int:
    try:
        r = base_append_mod.append(args.base, args.block)
    except Exception as e:
        print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False, indent=1))
        return 1
    print(json.dumps({"ok": True, **r}, ensure_ascii=False, indent=1))
    return 0


def cmd_base_os(args) -> int:
    try:
        action = args.action
        if action == "start":
            sp = None if args.state == ".base-os.json" else args.state
            r = base_os_mod.start(
                args.base, args.block, args.kind, title=args.title or "",
                draft=args.draft or [], section=args.section or "",
                spine_section=args.spine_section or "", source=args.source or "",
                proof_provenance=args.proof_provenance or "", state_path=sp,
                statement=args.statement or "",
                proof_status=args.proof_status or "",
            )
        elif action in {"declare", "assume", "define", "claim", "infer", "compute", "note", "temp-import"}:
            step_kind = "import" if action == "temp-import" else action
            r = base_os_mod.add_step(
                args.state, step_kind, formula=args.formula or "", label=args.label or "",
                rule=args.rule or "", rule_kind=args.rule_kind or "",
                anchor=args.anchor or "", premises=args.premises or [],
                body=args.body or "", aux=args.aux or False,
                proves=args.proves or "",
                source=args.source or "",
            )
        elif action == "import":
            r = base_os_mod.import_ref(args.state, args.step or "")
        elif action == "undo":
            r = base_os_mod.undo(args.state)
        elif action == "statement":
            r = base_os_mod.set_statement(args.state, args.text or "")
        elif action == "show":
            r = base_os_mod.show(args.state, as_json=args.json)
            if not args.json:
                print(r)
                return 0
        elif action == "check":
            r = base_os_mod.check_path(args.state)
        elif action == "commit":
            r = base_os_mod.commit(args.state)
        elif action == "abort":
            r = base_os_mod.abort(args.state)
        else:
            raise ValueError(f"unknown action: {action}")
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if (not isinstance(r, dict) or r.get("ok", True)) else 1
    except Exception as e:
        print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False, indent=1))
        return 1


def cmd_lecture_merge(args) -> int:
    r = lecture_merge_mod.run(args.base, args.teach, args.out, args.json_out)
    print(json.dumps({"blocks": r["blocks"], "comments": r["comments"], "out": r["out"]},
                     ensure_ascii=False, indent=1))
    return 0


def cmd_lecture_tex(args) -> int:
    r = lecture_tex_mod.run(args.base, args.teach, args.out,
                            compile_pdf=not args.no_pdf, xelatex=args.xelatex)
    print(json.dumps({k: r[k] for k in ("tex", "pdf", "status")}, ensure_ascii=False, indent=1))
    if r.get("status") == "latex-error":
        print(r.get("log", "")[-2000:])
    return 0 if r.get("status") in ("ok", "tex-only") else 1


def cmd_lecture_html(args) -> int:
    r = lecture_html_mod.run(args.base, args.teach, args.out)
    print(json.dumps({"html": r["html"], "assets": r["assets"],
                      "blocks": r["blocks"], "comments": r["comments"]},
                     ensure_ascii=False, indent=1))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="echo")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("docs")
    p.set_defaults(func=cmd_docs)

    p = sub.add_parser("note-check")
    p.add_argument("file")
    p.set_defaults(func=cmd_note_check)

    p = sub.add_parser("decl-index")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_decl_index)

    p = sub.add_parser("probe")
    p.add_argument("--seeds", default="")
    p.add_argument("--from-branch", action="store_true")
    p.add_argument("--depth", type=int, default=None)
    p.add_argument("--max-nodes", type=int, default=400)
    p.add_argument("--pack", default="spike")
    p.set_defaults(func=cmd_probe)

    p = sub.add_parser("goal")
    p.add_argument("--from", dest="source", choices=["undergrad", "overview", "1000", "100", "target", "module", "area"], default="target")
    p.add_argument("--section", default=None)
    p.add_argument("--area", default=None)
    p.add_argument("--modules", default=None)
    p.add_argument("--all-modules", action="store_true")
    p.add_argument("--group", default=None)
    p.add_argument("--query", default=None)
    p.add_argument("--target", default=None)
    p.add_argument("--targets", default=None)
    p.add_argument("--pack", default="spike")
    p.add_argument("--depth", default="D2", choices=["D1", "D2", "D3"])
    p.add_argument("--max-targets", type=int, default=12)
    p.add_argument("--module-prefix", default=None)
    p.add_argument("--base-modules", default="")
    p.set_defaults(func=cmd_goal)

    p = sub.add_parser("check")
    p.add_argument("--pack", default="spike")
    p.add_argument("--no-sig", action="store_true")
    p.add_argument("--write", action="store_true", help="回填 verdict 到 units")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("gate")
    p.add_argument("--pack", default="spike")
    p.add_argument("--no-sig", action="store_true")
    p.add_argument("--strict", action="store_true", help="E11–E13 也参与 gate")
    p.add_argument("--write", action="store_true", help="回填 verdict 到 units")
    p.set_defaults(func=cmd_gate)

    p = sub.add_parser("downstream")
    p.add_argument("--pack", default="spike")
    p.set_defaults(func=cmd_downstream)

    p = sub.add_parser("plan")
    p.add_argument("--pack", default="lib-topology")
    p.add_argument("--limit", type=int, default=15)
    p.add_argument("--mode", choices=["learn", "import", "topic"], default=None)
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("concepts")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--out", default=None)
    p.add_argument("--limit", type=int, default=20)
    p.set_defaults(func=cmd_concepts)

    p = sub.add_parser("plan-v2")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--out", default=None)
    p.add_argument("--limit", type=int, default=20)
    p.set_defaults(func=cmd_plan_v2)

    p = sub.add_parser("source")
    p.add_argument("--module", required=True)
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_source)

    p = sub.add_parser("segment-brief")
    p.add_argument("module")
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_segment_brief)

    p = sub.add_parser("segment-graph")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_segment_graph)

    p = sub.add_parser("segment-check")
    p.add_argument("module")
    p.add_argument("file")
    p.add_argument("--require-lean", action="store_true", help="python_fallback 视为 error")
    p.set_defaults(func=cmd_segment_check)

    p = sub.add_parser("boundaries")
    p.add_argument("module")
    p.add_argument("--out", default=None)
    p.add_argument("--limit", type=int, default=40)
    p.set_defaults(func=cmd_boundaries)

    p = sub.add_parser("unit-order")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--annotate", action="store_true")
    p.set_defaults(func=cmd_unit_order)

    p = sub.add_parser("lessons")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--out", default=None)
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--role", choices=["concept", "supporting_concept", "api", "utility"], default=None)
    p.set_defaults(func=cmd_lessons)

    p = sub.add_parser("plan-v3")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--out", default=None)
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--repair", action="store_true")
    p.set_defaults(func=cmd_plan_v3)

    p = sub.add_parser("brief")
    p.add_argument("--pack", default="spike")
    p.add_argument("--unit", default=None)
    p.add_argument("--atom", default=None)
    p.add_argument("--concept", default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_brief)

    p = sub.add_parser("spec")
    p.add_argument("--pack", default="spike")
    p.add_argument("--unit", default=None)
    p.add_argument("--all", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--draft", action="store_true", help="unit 不存在时回落到 drafts/")
    p.set_defaults(func=cmd_spec)

    p = sub.add_parser("promote")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--unit", required=True)
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_promote)

    p = sub.add_parser("gen")
    p.add_argument("--pack", default="lib-topology-core")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--concept", default=None)
    p.set_defaults(func=cmd_gen)

    p = sub.add_parser("know")
    p.add_argument("--pack", default="spike")
    p.add_argument("--atom", required=True)
    p.add_argument("--undo", action="store_true")
    p.set_defaults(func=cmd_know)

    p = sub.add_parser("layers")
    p.add_argument("--pack", default="measure-area")
    p.set_defaults(func=cmd_layers)

    p = sub.add_parser("frontier")
    p.add_argument("--pack", default="measure")
    p.add_argument("--limit", type=int, default=30)
    p.add_argument("--add", default=None)
    p.add_argument("--add-module", dest="add_module", default=None)
    p.add_argument("--atoms", action="store_true")
    p.add_argument("--filter", choices=["all", "base", "content"], default="all")
    p.add_argument("--reason", default="")
    p.add_argument("--remove", default=None)
    p.set_defaults(func=cmd_frontier)

    p = sub.add_parser("coverage")
    p.add_argument("--pack", default="lib-topology-core")
    p.add_argument("--from", dest="source", choices=["undergrad", "overview"], default="undergrad")
    p.add_argument("--section", default="Topology")
    p.set_defaults(func=cmd_coverage)

    p = sub.add_parser("sigranges")
    p.add_argument("--pack", default="spike")
    p.set_defaults(func=cmd_sigranges)

    p = sub.add_parser("render")
    p.add_argument("--pack", default="spike")
    p.set_defaults(func=cmd_render)

    p = sub.add_parser("docdebt")
    p.add_argument("--pack", default="spike")
    p.set_defaults(func=cmd_docdebt)

    p = sub.add_parser("branch-check")
    p.add_argument("--pack", default="measure-area")
    p.set_defaults(func=cmd_branch_check)

    p = sub.add_parser("pipeline")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--refresh", action="store_true")
    p.add_argument("--gate", action="store_true")
    p.set_defaults(func=cmd_pipeline)

    p = sub.add_parser("status")
    p.add_argument("--pack", default="spike")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("course")
    p.add_argument("action", choices=["init", "show", "validate"], nargs="?", default="show")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--topic", default=None)
    p.add_argument("--outcome", default=None)
    p.add_argument("--depth", default=None)
    p.add_argument("--background", default=None)
    p.add_argument("--reference", default=None)
    p.add_argument("--range", dest="range", default=None)
    p.add_argument("--area", default=None)
    p.set_defaults(func=cmd_course)

    p = sub.add_parser("module-graph")
    p.add_argument("--pack", default="measure-area")
    p.set_defaults(func=cmd_module_graph)

    p = sub.add_parser("module-lecture")
    p.add_argument("action", choices=["status", "init", "check"], nargs="?", default="status")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--module", default=None)
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_module_lecture)

    p = sub.add_parser("teach")
    p.add_argument("action", choices=["status", "search", "record", "exercise"], nargs="?", default="status")
    p.add_argument("--pack", default="measure-area")
    p.add_argument("--module", default=None)
    p.add_argument("--query", default="")
    p.add_argument("--question", default="")
    p.add_argument("--answer", default="")
    p.add_argument("--tags", default="")
    p.add_argument("--limit", type=int, default=8)
    p.set_defaults(func=cmd_teach)

    p = sub.add_parser("draft-map")
    p.add_argument("--draft", required=True)
    p.add_argument("--base", required=True)
    p.set_defaults(func=cmd_draft_map)

    p = sub.add_parser("range-coverage")
    p.add_argument("--draft", default=None)
    p.add_argument("--module", required=True)
    p.add_argument("--pack", default="measure-area")
    p.set_defaults(func=cmd_range_coverage)

    p = sub.add_parser("provenance")
    p.add_argument("--base", required=True)
    p.set_defaults(func=cmd_provenance)

    p = sub.add_parser("teach-check")
    p.add_argument("--teach", required=True)
    p.add_argument("--base", required=True)
    p.set_defaults(func=cmd_teach_check)

    p = sub.add_parser("base-append")
    p.add_argument("--base", required=True)
    p.add_argument("--block", required=True)
    p.set_defaults(func=cmd_base_append)

    p = sub.add_parser("base-os")
    p.add_argument("action", choices=["start", "statement", "declare", "assume", "define", "claim",
                                      "infer", "compute", "note", "import", "temp-import", "undo",
                                      "show", "check", "commit", "abort"])
    p.add_argument("--state", default=".base-os.json")
    p.add_argument("--base")
    p.add_argument("--block")
    p.add_argument("--kind")
    p.add_argument("--title")
    p.add_argument("--draft", nargs="*", type=int, default=[])
    p.add_argument("--section")
    p.add_argument("--spine-section")
    p.add_argument("--source")
    p.add_argument("--proof-provenance")
    p.add_argument("--proof-status")
    p.add_argument("--statement")
    p.add_argument("--text")
    p.add_argument("--formula")
    p.add_argument("--label")
    p.add_argument("--rule")
    p.add_argument("--rule-kind")
    p.add_argument("--anchor")
    p.add_argument("--from", dest="premises", nargs="*", default=[])
    p.add_argument("--aux", action="store_true")
    p.add_argument("--proves")
    p.add_argument("--step")
    p.add_argument("--body")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_base_os)

    p = sub.add_parser("lecture-merge")
    p.add_argument("--base", required=True)
    p.add_argument("--teach", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--json-out", default=None)
    p.set_defaults(func=cmd_lecture_merge)

    p = sub.add_parser("lecture-tex")
    p.add_argument("--base", required=True)
    p.add_argument("--teach", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--no-pdf", action="store_true")
    p.add_argument("--xelatex", default=None)
    p.set_defaults(func=cmd_lecture_tex)

    p = sub.add_parser("lecture-html")
    p.add_argument("--base", required=True)
    p.add_argument("--teach", required=True)
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_lecture_html)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
