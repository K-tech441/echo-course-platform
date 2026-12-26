"""判据引擎 E1–E18（唯一实现）。

gate policy（2026-12-11 审计后）：
- core = E1,E2,E3,E4,E5,E6,E11,E12,E15
- strict 再加 E13,E14,E16
- E7/E8/E9/E10/E17/E18 只报（E17 的失败并入 E4；E18 是 segment source index）
"""

from __future__ import annotations

import json
from pathlib import Path

from . import build, config, docs, lean, probe, plan as plan_mod, spec as spec_mod

VALID_STATES = {"未知", "未讲", "讲到", "已验"}

# gate policy（2026-12-11 审计后）：
# 只按失败模式收口；E7/E8/E9/E10/E17 保留为 advisory。
GATE_CORE = ("E1", "E2", "E3", "E4", "E5", "E6", "E11", "E12", "E15")
GATE_STRICT = GATE_CORE + ("E13", "E14", "E16")
GATE_ADVISORY = ("E7", "E8", "E9", "E10", "E17", "E18")
SUPPORTED_CHECKERS = {"keyword_coverage", "lean_proof", "fill_blank"}


def ok(detail: str = "") -> dict:
    return {"status": "ok", "detail": [detail] if detail else []}


def fail(detail: str) -> dict:
    return {"status": "fail", "detail": [detail]}


def warn(detail: str) -> dict:
    return {"status": "warn", "detail": [detail]}


def pending(detail: str) -> dict:
    return {"status": "pending", "detail": [detail]}


def _read_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def _slice(path: str, lines: list[int]) -> str:
    text = (config.MATHLIB / path).read_text(encoding="utf-8", errors="replace").split("\n")
    a, b = lines
    return "\n".join(text[a - 1 : b])


# ---------------------------------------------------------------- E1

def check_e1(atoms_doc: dict, verify_sig: bool = True) -> dict:
    atoms = atoms_doc["atoms"]
    problems = []
    for a in atoms:
        p = config.module_to_file(a["module"])
        if p is None:
            problems.append(f"{a['fqn']}: 模块文件不存在 {a['module']}")
        if not a.get("sig_hash", "").startswith("u64:"):
            problems.append(f"{a['fqn']}: sig_hash 格式不对")
    if problems:
        return {"status": "fail", "detail": problems}
    if not verify_sig:
        return ok(f"{len(atoms)} 个原子：模块文件与哈希字段格式通过（未复跑探针）")
    names = [a["fqn"] for a in atoms]
    d = probe.run_probe(names, depth=0, max_nodes=len(names) + 10)
    fresh = {n["name"]: "u64:" + n["sigHash"] for n in d["nodes"]}
    stale = [f"{a['fqn']}: 归档 {a['sig_hash']} ≠ 现场 {fresh.get(a['fqn'], 'MISSING')}" for a in atoms if fresh.get(a["fqn"]) != a["sig_hash"]]
    if stale:
        return {"status": "fail", "detail": stale}
    return ok(f"{len(atoms)} 个原子：现场探针复核签名一致（{d.get('elapsed_s')}s）")


# ---------------------------------------------------------------- E2

def _check_prov(prov: dict, atoms: dict, index: dict, section: str) -> list[str]:
    errs = []
    kind = prov.get("kind")
    if kind in ("docstring", "module_doc"):
        path = prov.get("file")
        lines = prov.get("lines")
        if not path or not lines or len(lines) != 2:
            return [f"{section}: {kind} 缺 file/lines"]
        full = config.MATHLIB / path
        if not full.exists():
            return [f"{section}: 文档文件不存在 {path}"]
        try:
            text = _slice(path, lines)
        except IndexError:
            return [f"{section}: 行区间越界 {path}:{lines}"]
        if docs.hash_text(text) != prov.get("hash"):
            errs.append(f"{section}: {kind} 哈希不符 {path}:{lines}（文件变了或坐标抄错）")
    elif kind == "sig":
        a = atoms.get(prov.get("fqn"))
        if a is None:
            errs.append(f"{section}: 签名指针指向不存在的原子 {prov.get('fqn')}")
        elif a["sig_hash"] != prov.get("sig_hash"):
            errs.append(f"{section}: 签名哈希不一致 {prov.get('fqn')}")
    elif kind == "yaml":
        pool = index.get("hundred", []) + index.get("thousand", []) if prov.get("id") else index.get("overview", []) + index.get("undergrad", [])
        hit = any(
            (prov.get("id") and e.get("id") == prov.get("id"))
            or (not prov.get("id") and e.get("area") == prov.get("area") and e.get("group") == prov.get("group") and e.get("concept") == prov.get("concept"))
            for e in pool
        )
        if not hit:
            errs.append(f"{section}: yaml 条目不存在 {prov}")
    elif kind == "downstream":
        a = atoms.get(prov.get("atom"))
        if a is None:
            errs.append(f"{section}: downstream 指向不存在的原子")
        else:
            scope = prov.get("scope", "closure")
            val = a["downstream"]["count"] if scope == "closure" else a["downstream"].get("lexical_hosts")
            if val != prov.get("value"):
                errs.append(f"{section}: downstream 数字不符（{scope}）{val} ≠ {prov.get('value')}")
    elif kind == "generated":
        if section not in ("motivation", "checklist"):
            errs.append(f"{section}: generated 只允许用于连接性散文")
    else:
        errs.append(f"{section}: 未知 provenance kind={kind}")
    return errs


def check_e2(unit: dict, atoms_doc: dict, index: dict) -> dict:
    atoms = {a["id"]: a for a in atoms_doc["atoms"]}
    errs = []
    secs = unit.get("sections", {})
    for name in ("motivation", "statement"):
        sec = secs.get(name, {})
        provs = sec.get("provenance", [])
        if not provs:
            errs.append(f"{name}: 缺 provenance")
        for p in provs:
            errs.extend(_check_prov(p, atoms, index, name))
    a = atoms.get(unit.get("atom"))
    if a is None:
        return fail(f"unit.atom 不在 atoms.json: {unit.get('atom')}")
    if not any(p.get("kind") == "sig" and p.get("fqn") == a["id"] for p in secs.get("statement", {}).get("provenance", [])):
        errs.append("statement: 必须有一条 sig provenance 指向本原子")
    # 骨架的 by：按步骤类型要求层集合
    #   proof      → 边必须含 B（证明里真的要再用）
    #   reading    → 边必须含 A（只在读陈述时用到）
    #   definition → def-unfold，或含 A 的边
    for step in secs.get("skeleton", []):
        kind = step.get("kind", "proof")
        if kind == "proof":
            allowed = {p["atom"] for p in a["prereqs"] if "B" in p["layers"]} | {"def-unfold"}
        elif kind == "reading":
            allowed = {p["atom"] for p in a["prereqs"] if "A" in p["layers"]}
        elif kind == "definition":
            allowed = {p["atom"] for p in a["prereqs"] if "A" in p["layers"]} | {"def-unfold"}
        else:
            errs.append(f"骨架第 {step.get('step')} 步 kind 非法：{kind}")
            continue
        for b in step.get("by", []):
            if b not in allowed:
                errs.append(f"骨架第 {step.get('step')} 步（{kind}）引用不满足层要求：{b}")
        if not step.get("by"):
            errs.append(f"骨架第 {step.get('step')} 步缺依据")
    # 概念指针必须存在于原子池
    for c in secs.get("concepts", []):
        if c.get("pointer") not in atoms:
            errs.append(f"概念 {c.get('term')} 指针不存在：{c.get('pointer')}")
    # E10 的 docstring 检查并入 provenance：有 docstring 就必须引用
    if a.get("doc", {}).get("docstring"):
        if not any(p.get("kind") == "docstring" for p in secs.get("statement", {}).get("provenance", [])):
            errs.append("statement: 本原子有 docstring，但没有 docstring provenance")
    return {"status": "fail", "detail": errs} if errs else ok("provenance / 骨架依据 / 概念指针均通过")


# ---------------------------------------------------------------- E3

def check_e3(unit: dict, atoms_doc: dict, units_all: list[dict]) -> dict:
    atoms = {a["id"]: a for a in atoms_doc["atoms"]}
    a = atoms.get(unit.get("atom"))
    if a is None:
        return fail("原子不存在")
    secs = unit.get("sections", {})
    st = secs.get("statement", {})
    errs = []
    if not st.get("prose") or not st.get("symbols"):
        errs.append("statement 需要 prose 与 symbols 两轨")
    hyps = secs.get("hypotheses", [])
    idx = {h.get("binder") for h in hyps}
    need = set(range(len(a.get("binders", []))))
    if need - idx:
        errs.append(f"未覆盖的 binder 下标：{sorted(need - idx)}")
    for h in hyps:
        if not h.get("prose"):
            errs.append(f"binder {h.get('binder')}: 缺 prose")
        if h.get("drop_example") is None:
            errs.append(f"binder {h.get('binder')}: 缺 drop_example（去掉会怎样）")
    text = (st.get("prose", "") + "\n" + st.get("symbols", "")).lower()
    return {"status": "fail", "detail": errs} if errs else ok("binder 覆盖 / 双轨可查")


# ---------------------------------------------------------------- E4

def check_e4(unit: dict, units_all: list[dict], atoms_doc: dict, branch: dict, plan: dict | None = None) -> dict:
    atoms = {a["id"]: a for a in atoms_doc["atoms"]}
    unit_of_atom: dict[str, dict] = {}
    for u in units_all:
        for a in [u.get("atom")] + list(u.get("covered_atoms", [])):
            if a:
                unit_of_atom[a] = u
    errs = []
    a = atoms.get(unit.get("atom"))
    if plan and plan.get("order"):
        pos = {n: i for i, n in enumerate(plan["order"])}
        cur = pos.get(unit["atom"])
        if cur is None:
            return ok("本原子在基底（base）里，不参与教学序")
        for p in (a or {}).get("prereqs", []):
            dep = p["atom"]
            dep_unit = unit_of_atom.get(dep)
            if dep_unit and pos.get(dep, 10**9) >= cur:
                errs.append(f"前置 {dep} 的单元 {dep_unit['unit']} 在教学序里不靠前")
        for fr in unit.get("forward_refs", []):
            tgt_atom = (unit_of_atom.get(fr.get("discharge_at"), {}) or {}).get("atom")
            if tgt_atom and pos.get(tgt_atom, -1) <= cur:
                errs.append(f"前瞻债 {fr.get('term')} 的还债单元不在后面")
        return {"status": "fail", "detail": errs} if errs else ok("按 plan.json 的序：前置在前、还债在后")

    order = {u["unit"]: i for i, u in enumerate(sorted(units_all, key=lambda u: u["unit"]))}
    known = set(branch.get("learner", {}).get("known", [])
                or (branch.get("meta") or {}).get("known", []))
    for p in (a or {}).get("prereqs", []):
        dep = p["atom"]
        if dep in known:
            continue
        dep_unit = next((u for u, at in ((x["unit"], x["atom"]) for x in units_all) if at == dep), None)
        if dep_unit and order[dep_unit] >= order[unit["unit"]]:
            errs.append(f"前置 {dep} 的单元 {dep_unit} 排在后面")
    for fr in unit.get("forward_refs", []):
        tgt = fr.get("discharge_at")
        if tgt in order and order[tgt] <= order[unit["unit"]]:
            errs.append(f"前瞻债 {fr.get('term')} 的还债单元 {tgt} 不在后面")
    return {"status": "fail", "detail": errs} if errs else ok("前置单元都在前面；前瞻债都在后面还")


# ---------------------------------------------------------------- E5

def collect_lean(unit: dict) -> list[tuple[str, str]]:
    secs = unit.get("sections", {})
    out = []
    if secs.get("lean", {}).get("code"):
        out.append(("lean.code", secs["lean"]["code"]))
    for i, ex in enumerate(secs.get("exercises", [])):
        if ex.get("kind") in ("proof", "counterexample") and ex.get("lean"):
            out.append((f"exercise[{i}]", ex["lean"]))
    for i, ex in enumerate(unit.get("examples", [])):
        if ex.get("lean"):
            out.append((f"example[{i}]", ex["lean"]))
    return out


def check_e5(unit: dict) -> dict:
    blocks = collect_lean(unit)
    if not blocks:
        return pending("没有 Lean 片段（E5 无对象）")
    code = "\n\n".join(f"-- {name}\n{c}" for name, c in blocks)
    r = lean.compile_code(code)
    if r["ok"]:
        return ok(f"{len(blocks)} 段 Lean 全部编译通过" + ("（缓存）" if r.get("cached") else f"（{r.get('elapsed_s')}s）"))
    return fail("Lean 编译失败：\n" + r["output"][-2500:])


# ---------------------------------------------------------------- E6

def check_e6(unit: dict) -> dict:
    errs = []
    exercises = unit.get("sections", {}).get("exercises", [])
    preamble = unit.get("sections", {}).get("lean", {}).get("preamble", "")
    if not exercises:
        return fail("没有练习")
    spec_ex = (unit.get("spec") or {}).get("exercises") or []
    if spec_ex and len(spec_ex) != len(exercises):
        errs.append(f"sections.exercises={len(exercises)} 与 spec.exercises={len(spec_ex)} 不一致")
    for i, ex in enumerate(exercises):
        tag = f"exercise[{i}]:{ex.get('id', '?')}"
        kind = ex.get("kind")
        checker = ex.get("checker")
        if checker not in SUPPORTED_CHECKERS:
            errs.append(f"{tag} 不支持的 checker={checker}")
            continue
        if not ex.get("prompt") or ex.get("solution") in (None, ""):
            errs.append(f"{tag} 缺 prompt/solution")
            continue
        if checker == "keyword_coverage":
            kws = ex.get("keywords", [])
            if not kws:
                errs.append(f"{tag} keyword_coverage 缺 keywords")
            for k in kws:
                if k not in ex["solution"]:
                    errs.append(f"{tag} 参考答案缺少关键词 {k}")
        else:
            code = ex.get("lean") or ex.get("solution")
            if not code:
                errs.append(f"{tag} 缺可编译答案")
            else:
                r = lean.compile_code((preamble + "\n\n" if preamble else "") + code)
                if not r["ok"]:
                    errs.append(f"{tag} 参考解编译失败")
    return {"status": "fail", "detail": errs} if errs else ok(f"{len(exercises)} 道练习的 checker 与参考解均通过")


# ---------------------------------------------------------------- E7

def check_e7(pack: str, unit: dict) -> dict:
    p = config.pack_dir(pack) / "lint" / f"units-{unit['unit']}.json"
    if not p.exists():
        return pending(f"缺 E7 证据：{p.relative_to(config.ROOT)}（外部 notation_lint 结果）")
    d = _read_json(p)
    v = d.get("violations", [])
    if v:
        return fail(f"notation_lint 违规 {len(v)} 条：" + "; ".join(str(x) for x in v[:5]))
    return ok(f"notation_lint 零违规（{d.get('checked_at', '?')}）")


# ---------------------------------------------------------------- E8

def check_e8(pack: str, unit: dict, atoms_doc: dict) -> dict:
    p = config.pack_dir(pack) / "ledger.json"
    if not p.exists():
        return ok("无台账（尚未开始学习）")
    led = _read_json(p)
    atoms = {a["id"] for a in atoms_doc["atoms"]}
    errs = []
    for aid, rec in led.get("atoms", {}).items():
        if aid not in atoms:
            errs.append(f"台账里的原子不存在：{aid}")
        if rec.get("state") not in VALID_STATES:
            errs.append(f"{aid}: 非法状态 {rec.get('state')}")
        if rec.get("state") == "已验" and not rec.get("evidence"):
            errs.append(f"{aid}: 已验但没有证据")
    return {"status": "fail", "detail": errs} if errs else ok("台账状态与证据链合法")


# ---------------------------------------------------------------- E9 / E10

def check_e9(unit: dict) -> dict:
    n = len(unit.get("sections", {}).get("concepts", []))
    chars = len(json.dumps(unit.get("sections", {}), ensure_ascii=False))
    msgs = []
    if n > 7:
        msgs.append(f"新概念 {n} 个 > 7")
    if chars > 20000:
        msgs.append(f"单元体积 {chars} 字符 > 20000")
    return warn("; ".join(msgs)) if msgs else ok()


def check_e10(unit: dict, atoms_doc: dict) -> dict:
    atoms = {a["id"]: a for a in atoms_doc["atoms"]}
    a = atoms.get(unit.get("atom"))
    if not a or not a.get("doc", {}).get("docstring"):
        return warn("本原子无 docstring（文档债），E10 无对象")
    used = any(p.get("kind") == "docstring" for p in unit.get("sections", {}).get("statement", {}).get("provenance", []))
    return ok("docstring 已被引用") if used else warn("本原子有 docstring，但陈述没有引用它")


# ---------------------------------------------------------------- E11–E16 spec
# 规范见 docs/讲义生成规范.md；唯一实现在 echo/spec.py。
# Phase 1：没有 spec 的旧单元只 warn，不阻塞 gate。

def _spec_group(unit: dict, key: str, label: str) -> dict:
    spec = unit.get("spec")
    if not isinstance(spec, dict):
        return warn("spec 未接入（Phase 1：规范见 docs/讲义生成规范.md）")
    problems = spec_mod.validate(spec)[key]
    return fail("；".join(problems)) if problems else ok(label)


def check_e11(unit: dict) -> dict:
    return _spec_group(unit, "E11", "claim ledger 有 D/M/P 事实来源")


def check_e12(unit: dict) -> dict:
    return _spec_group(unit, "E12", "例子/非例子齐全")


def check_e13(unit: dict) -> dict:
    return _spec_group(unit, "E13", "每个假设都有去掉后的 witness")


def check_e14(unit: dict) -> dict:
    return _spec_group(unit, "E14", "证明 provenance 与步粒度合格")


def check_e15(unit: dict) -> dict:
    return _spec_group(unit, "E15", "练习可检查且非复述")


def check_e16(unit: dict) -> dict:
    return _spec_group(unit, "E16", "润色字段齐全（thread/transitions/terms）")


def check_e17(unit: dict, units_all: list[dict], plan: dict | None) -> dict:
    """未登记的跨 unit 前向引用：概念/骨架/前置里用了后面的单元，却没有 forward_refs。"""
    if not plan or not plan.get("order"):
        return ok("无 plan，E17 无对象")
    pos = {n: i for i, n in enumerate(plan["order"])}
    cur = pos.get(unit.get("atom"))
    if cur is None:
        return ok("本原子在基底（base）里，不参与教学序")
    unit_of_atom: dict[str, dict] = {}
    for u in units_all:
        for a in [u.get("atom")] + list(u.get("covered_atoms", [])):
            if a:
                unit_of_atom[a] = u
    refs: set[str] = set()
    for c in unit.get("sections", {}).get("concepts", []):
        if c.get("pointer"):
            refs.add(c["pointer"])
    for step in unit.get("sections", {}).get("skeleton", []):
        for b in step.get("by", []):
            if b != "def-unfold":
                refs.add(b)
    for p in unit.get("prereqs_used", []):
        refs.add(p)
    errs = []
    for ref in sorted(refs):
        u2 = unit_of_atom.get(ref)
        if not u2 or u2["unit"] == unit["unit"]:
            continue
        if pos.get(ref, -1) > cur:
            if not any(fr.get("discharge_at") == u2["unit"] for fr in unit.get("forward_refs", [])):
                errs.append(f"引用了后面的单元 {u2['unit']}（{ref}），但没有 forward_refs 登记")
    return {"status": "fail", "detail": errs} if errs else ok("没有未登记的跨 unit 前向引用")

def check_e18(pack: str, unit: dict) -> dict:
    """Source-index check：unit 可选引用 segments.json，不是 unit 边界。"""
    if unit.get("schema_version") != "v3":
        return ok("legacy unit：不要求 source index")
    refs = list(unit.get("segment_ids") or [])
    if not refs:
        return ok("没有 segment_ids：segment 只是可选 source index")
    p = config.pack_dir(pack) / "segments.json"
    if not p.exists():
        return warn("有 segment_ids 但 segments.json 缺失；不阻塞，跑 pipeline --refresh")
    graph = _read_json(p)
    ids = set((graph.get("nodes") or {}).keys())
    missing = [x for x in refs if x not in ids]
    return fail(f"segment_ids 不在 source index 里：{missing[:8]}") if missing else ok(
        f"{len(refs)} 个 source-index 引用有效")


def check_pack(pack: str = "spike", verify_sig: bool = True, strict: bool = False,
               write: bool = False) -> dict:
    base = config.pack_dir(pack)
    atoms_doc = _read_json(base / "atoms.json")
    branch = _read_json(base / "branch.json") if (base / "branch.json").exists() else {}
    index = docs.load_docs_index()
    units = sorted((_read_json(p) for p in (base / "units").glob("*.json")), key=lambda u: u["unit"])
    plan = plan_mod.load_plan(pack)
    plan3_path = base / "plan_v3.json"
    plan3_missing = not plan3_path.exists()
    if plan3_path.exists():
        try:
            p3 = json.loads(plan3_path.read_text(encoding="utf-8"))
            order = [a for l in p3.get("lessons", []) for a in l.get("atoms", [])]
            if order:
                plan = {"order": order, "source": "plan_v3"}
        except json.JSONDecodeError:
            pass
    e1 = check_e1(atoms_doc, verify_sig=verify_sig)
    results = {}
    for u in units:
        e17 = check_e17(u, units, plan)
        e4 = check_e4(u, units, atoms_doc, branch, plan)
        if e17["status"] == "fail":
            e4 = fail("E17(merged into E4): " + "；".join(e17.get("detail", [])))
        v = {"E1": e1, "E2": check_e2(u, atoms_doc, index), "E3": check_e3(u, atoms_doc, units),
             "E4": e4, "E5": check_e5(u), "E6": check_e6(u),
             "E7": check_e7(pack, u), "E8": check_e8(pack, u, atoms_doc), "E9": check_e9(u),
             "E10": check_e10(u, atoms_doc), "E11": check_e11(u), "E12": check_e12(u),
             "E13": check_e13(u), "E14": check_e14(u), "E15": check_e15(u), "E16": check_e16(u),
             "E17": e17, "E18": check_e18(pack, u)}
        if plan3_missing and u.get("schema_version") == "v3":
            v["E4"] = fail("plan_v3.json 缺失：v3 unit 不能退回 v1 plan 序")
        u["verdict"] = v
        if write:
            (base / "units" / f"{u['unit']}.json").write_text(json.dumps(u, ensure_ascii=False, indent=1), encoding="utf-8")
        results[u["unit"]] = v
    policy = GATE_STRICT if strict else GATE_CORE
    gate_ok = bool(units) and all(
        all(results[u][c]["status"] == "ok" for c in policy) for u in results)
    return {"pack": pack, "units": results, "gate": gate_ok, "strict": strict,
            "policy": {"core": list(GATE_CORE), "strict": list(GATE_STRICT), "advisory": list(GATE_ADVISORY)}}
