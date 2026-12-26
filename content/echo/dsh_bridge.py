"""DSH 插件桥：给 dsh-echo 的 Node 工具提供 JSON。

用法（插件调用）：
    python -m echo.dsh_bridge status --pack spike
    python -m echo.dsh_bridge plan --pack measure-area --mode import --limit 20
    python -m echo.dsh_bridge next --pack spike --limit 10
    python -m echo.dsh_bridge gate --pack spike
    python -m echo.dsh_bridge frontier --pack measure --filter base --limit 20
    python -m echo.dsh_bridge render --pack spike

只输出一个 JSON 对象（stdout），错误也走 JSON：{"ok": false, "error": "..."}。
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
import traceback

from . import brief as brief_mod, build, checks, config, coverage, frontier, gen, goal, layers, plan as plan_mod, render, spec as spec_mod


def _branch(pack: str) -> dict:
    p = config.pack_dir(pack) / "branch.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def cmd_show(args) -> dict:
    """把「当前要展示的讲义」写到 packs/.echo-show.json；客户端轮询后自动全屏打开。"""
    import time
    pack = args.pack
    unit = str(args.unit)
    if not pack.startswith("beta-"):
        return {"ok": False, "error": f"legacy web lesson retired: {pack}; use a beta pack in the course platform"}
    p = config.PACKS / "validation" / pack / "units" / f"{unit}.md"
    if not p.exists():
        return {"ok": False, "error": f"讲义不存在：{p}"}
    data = {"ok": True, "pack": pack, "unit": unit, "course": getattr(args, "course", "") or "",
            "nonce": time.time_ns(),
            "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    out = config.PACKS / ".echo-show.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return data


def cmd_brief(args) -> dict:
    b = brief_mod.build_brief(args.pack, unit=args.unit, atom=args.atom, concept=args.concept)
    return {"ok": True, "brief": b, "markdown": brief_mod.to_markdown(b)}


def cmd_spec(args) -> dict:
    p = config.pack_dir(args.pack) / "units" / f"{args.unit}.json"
    if not p.exists():
        return {"ok": False, "error": f"unit 不存在：{p}"}
    u = json.loads(p.read_text(encoding="utf-8"))
    groups = spec_mod.validate(u.get("spec"))
    return {"ok": not any(groups.values()), "pack": args.pack, "unit": args.unit, "groups": groups}


def cmd_status(args) -> dict:
    pack = args.pack
    b = _branch(pack)
    p = plan_mod.load_plan(pack) or {}
    units = []
    for f in sorted((config.pack_dir(pack) / "units").glob("*.json")):
        u = json.loads(f.read_text(encoding="utf-8"))
        v = u.get("verdict", {})
        bad = [k for k, x in v.items() if x.get("status") in ("fail", "pending")]
        units.append({"unit": u["unit"], "atom": u["atom"], "status": u.get("status"),
                      "bad": bad})
    led = config.pack_dir(pack) / "ledger.json"
    ledger = json.loads(led.read_text(encoding="utf-8")) if led.exists() else {"atoms": {}}
    return {
        "ok": True, "pack": pack,
        "branch": {"id": b.get("id"), "mode": b.get("mode"), "area": b.get("area"),
                   "targets": b.get("goal", {}).get("targets", [])[:20],
                   "targets_n": len(b.get("goal", {}).get("targets", [])),
                   "frontier": b.get("frontier", []), "known": b.get("learner", {}).get("known", [])},
        "plan": p.get("stats", {}), "order_head": p.get("order", [])[:20],
        "units": units,
        "ledger": {k: v for k, v in list(ledger.get("atoms", {}).items()) if v.get("state") == "已验"},
    }


def cmd_plan(args) -> dict:
    p = plan_mod.build_plan(args.pack, mode=args.mode)
    order = p["order"][: args.limit]
    atoms = {a["fqn"]: a for a in build.load_atoms(args.pack)["atoms"]}
    seq = [{"atom": n, "module": atoms[n]["module"], "rank": atoms[n]["rank"],
            "doc_debt": atoms[n]["doc_debt"]} for n in order if n in atoms]
    return {"ok": True, "pack": args.pack, "mode": p.get("order_mode"),
            "stats": p["stats"], "sequence": seq,
            "bundles": [{k: b.get(k) for k in ("module", "topic", "size", "first_pos")}
                        for b in p.get("bundles", [])][:20],
            "layers": layers.layers(args.pack)["layers"] if args.with_layers else []}


def cmd_next(args) -> dict:
    p = plan_mod.load_plan(args.pack) or plan_mod.build_plan(args.pack)
    atoms = {a["fqn"]: a for a in build.load_atoms(args.pack)["atoms"]}
    led = config.pack_dir(args.pack) / "ledger.json"
    done = set()
    if led.exists():
        for n, rec in json.loads(led.read_text(encoding="utf-8")).get("atoms", {}).items():
            if rec.get("state") == "已验":
                done.add(n)
    nxt = [n for n in p["order"] if n not in done][: args.limit]
    return {"ok": True, "pack": args.pack,
            "next": [{"atom": n, "module": atoms[n]["module"], "rank": atoms[n]["rank"],
                      "doc_debt": atoms[n]["doc_debt"]} for n in nxt if n in atoms]}


def cmd_gate(args) -> dict:
    r = checks.check_pack(args.pack, verify_sig=not args.no_sig, strict=args.strict)
    return {"ok": r["gate"], "pack": args.pack, "gate": r["gate"],
            "strict": r.get("strict", False), "units": r["units"]}


def cmd_frontier(args) -> dict:
    groups = frontier.suggest_groups(args.pack)
    if args.filter == "base":
        groups = [g for g in groups if g["auto_base"]]
    elif args.filter == "content":
        groups = [g for g in groups if not g["auto_base"]]
    return {"ok": True, "pack": args.pack,
            "groups": groups[: args.limit],
            "current": _branch(args.pack).get("frontier", [])}


def cmd_render(args) -> dict:
    paths = render.render_pack(args.pack)
    return {"ok": True, "pack": args.pack, "rendered": [str(p) for p in paths]}


def cmd_coverage(args) -> dict:
    return {"ok": True, **coverage.report(args.pack, args.source, args.section)}


def cmd_gen(args) -> dict:
    paths = gen.draft_units(args.pack, limit=args.limit)
    return {"ok": True, "pack": args.pack, "drafts": [str(p) for p in paths]}


def cmd_course_create(args) -> dict:
    """Create a top-level course record from an agent intake."""
    topic = (args.topic or "").strip()
    if not topic:
        return {"ok": False, "error": "topic 为空"}
    root = config.ROOT
    courses_dir = root / "courses"
    courses_dir.mkdir(parents=True, exist_ok=True)
    cid = (args.course_id or "").strip()
    if not cid:
        slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
        cid = slug or ("course-" + _dt.datetime.now().strftime("%Y%m%d%H%M%S"))
    if not re.fullmatch(r"[A-Za-z0-9_-]+", cid):
        return {"ok": False, "error": "course_id 只允许 [A-Za-z0-9_-]"}
    if (courses_dir / f"{cid}.json").exists():
        return {"ok": False, "error": f"course 已存在：{cid}"}
    packs = [x.strip() for x in (args.modules or "").split(",") if x.strip()]
    roadmap = {}
    rp = root / "packs" / "validation" / "module_roadmap.json"
    if rp.exists():
        roadmap = json.loads(rp.read_text(encoding="utf-8"))
    order_names = roadmap.get("order") or []
    trans = roadmap.get("transitive") or {}
    modules = []
    for i, pack in enumerate(packs):
        mp = root / "packs" / "validation" / pack / "manifest.json"
        if not mp.exists():
            return {"ok": False, "error": f"beta pack 不存在：{pack}"}
        mod = json.loads(mp.read_text(encoding="utf-8")).get("module", "")
        mid = pack[len("beta-"):] if pack.startswith("beta-") else pack
        prereqs = []
        for other_pack in packs:
            if other_pack == pack:
                continue
            op = root / "packs" / "validation" / other_pack / "manifest.json"
            om = json.loads(op.read_text(encoding="utf-8")).get("module", "")
            if om in (trans.get(mod) or []) and om in order_names:
                prereqs.append(other_pack[len("beta-"):] if other_pack.startswith("beta-") else other_pack)
        modules.append({
            "id": mid,
            "order": i + 1,
            "pack": pack,
            "module": mod,
            "title": mod.split(".")[-1],
            "summary": "占位：由课程 intake 生成，等待内容补充。",
            "status": "planned",
            "prerequisites": sorted(set(prereqs)),
        })
    if not modules:
        return {"ok": False, "error": "modules 不能为空；请给 beta pack 列表"}
    completed = [x.strip() for x in (args.completed or "").split(",") if x.strip()]
    course = {
        "schema": "echo-course/v1",
        "id": cid,
        "title": topic,
        "subtitle": "agent intake",
        "description": "由 Echo 课程 intake 立项；内容与模块计划可继续细化。",
        "level": args.depth or "",
        "status": "intake",
        "agent_role": "course-lead",
        "session_id": args.session_id or "",
        "notes": "module prerequisites 来自 beta module_roadmap；教学顺序仍需人工/agent 复核。",
        "intake": {
            "topic": topic,
            "background": args.background or "",
            "depth": args.depth or "",
            "reference": args.reference or "",
        },
        "completed_modules": completed,
        "modules": modules,
    }
    (courses_dir / f"{cid}.json").write_text(json.dumps(course, ensure_ascii=False, indent=2), encoding="utf-8")
    ip = courses_dir / "index.json"
    idx = json.loads(ip.read_text(encoding="utf-8")) if ip.exists() else {"schema": "echo-course-index/v1", "courses": []}
    idx.setdefault("courses", []).append({
        "id": cid,
        "title": topic,
        "description": course["description"],
        "path": f"{cid}.json",
    })
    ip.write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "course_id": cid, "path": str(courses_dir / f"{cid}.json"), "modules": modules}


def cmd_answer(args) -> dict:
    """Write an answer for the reader's selection question (reader polls it)."""
    import time
    text = (args.text or "").strip()
    if not text:
        return {"ok": False, "error": "answer text 为空"}
    data = {
        "ok": True,
        "pack": args.pack,
        "course": args.course or "",
        "unit": str(args.unit or ""),
        "anchor": args.anchor or "",
        "text": text,
        "nonce": time.time_ns(),
        "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    if args.course:
        safe = re.sub(r"[^A-Za-z0-9_-]+", "_", args.course).strip("_") or "_"
        out = config.PACKS / ".echo-answers" / f"{safe}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
    else:
        out = config.PACKS / ".echo-answer.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="echo.dsh_bridge")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("status"); p.add_argument("--pack", default="spike"); p.set_defaults(fn=cmd_status)
    p = sub.add_parser("show"); p.add_argument("--pack", default="spike")
    p.add_argument("--unit", required=True); p.add_argument("--course", default="")
    p.set_defaults(fn=cmd_show)
    p = sub.add_parser("spec"); p.add_argument("--pack", default="spike")
    p.add_argument("--unit", required=True); p.set_defaults(fn=cmd_spec)
    p = sub.add_parser("brief"); p.add_argument("--pack", default="spike")
    p.add_argument("--unit", default=None); p.add_argument("--atom", default=None)
    p.add_argument("--concept", default=None)
    p.set_defaults(fn=cmd_brief)
    p = sub.add_parser("plan"); p.add_argument("--pack", default="spike")
    p.add_argument("--mode", choices=["import", "learn", "topic"], default=None)
    p.add_argument("--limit", type=int, default=20); p.add_argument("--with-layers", action="store_true")
    p.set_defaults(fn=cmd_plan)
    p = sub.add_parser("next"); p.add_argument("--pack", default="spike")
    p.add_argument("--limit", type=int, default=10); p.set_defaults(fn=cmd_next)
    p = sub.add_parser("gate"); p.add_argument("--pack", default="spike")
    p.add_argument("--no-sig", action="store_true")
    p.add_argument("--strict", action="store_true")
    p.set_defaults(fn=cmd_gate)
    p = sub.add_parser("frontier"); p.add_argument("--pack", default="measure")
    p.add_argument("--filter", choices=["all", "base", "content"], default="all")
    p.add_argument("--limit", type=int, default=20); p.set_defaults(fn=cmd_frontier)
    p = sub.add_parser("render"); p.add_argument("--pack", default="spike"); p.set_defaults(fn=cmd_render)
    p = sub.add_parser("coverage"); p.add_argument("--pack", default="lib-topology-core")
    p.add_argument("--source", choices=["undergrad", "overview"], default="undergrad")
    p.add_argument("--section", default="Topology"); p.set_defaults(fn=cmd_coverage)
    p = sub.add_parser("gen"); p.add_argument("--pack", default="lib-topology-core")
    p.add_argument("--limit", type=int, default=10); p.set_defaults(fn=cmd_gen)
    p = sub.add_parser("course-create")
    p.add_argument("--topic", required=True)
    p.add_argument("--pack", default="spike")
    p.add_argument("--course-id", "--course_id", dest="course_id", default="")
    p.add_argument("--background", default="")
    p.add_argument("--depth", default="")
    p.add_argument("--reference", default="")
    p.add_argument("--modules", default="")
    p.add_argument("--completed", default="")
    p.add_argument("--session-id", "--session_id", dest="session_id", default="")
    p.set_defaults(fn=cmd_course_create)
    p = sub.add_parser("answer")
    p.add_argument("--pack", default="beta-trim")
    p.add_argument("--course", default="")
    p.add_argument("--unit", default="")
    p.add_argument("--anchor", default="")
    p.add_argument("--text", required=True)
    p.set_defaults(fn=cmd_answer)

    args = ap.parse_args(argv)
    try:
        out = args.fn(args)
    except Exception as e:  # noqa: BLE001
        out = {"ok": False, "error": f"{type(e).__name__}: {e}",
               "trace": traceback.format_exc()[-2000:]}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
