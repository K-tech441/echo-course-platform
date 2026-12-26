"""讲义规格 spec：先声明后散文。

设计目标：把「不幻觉」从口号变成结构——
- 只有 D/M/P 三类 claim 允许当事实；I 是教学推断，E 是例子；
- 定义单元必须有备选定义与代价；定理单元每个假设必须有去掉后的 witness；
- 证明必须标 provenance（mathlib / reconstructed / sketch）；
- 润色（polish）有独立的字段与检查：thread / transitions / terms。

E11–E16 的唯一实现在这里；checks.py 只做包装。
"""

from __future__ import annotations

import re

TYPES = {"definition", "theorem", "construction"}
CLAIM_KINDS = {"D", "M", "P", "I", "E"}
FACT_KINDS = {"D", "M", "P"}
PROVENANCE = {"mathlib", "reconstructed", "sketch", "definition"}
CHECKERS = {"lean", "exact", "rubric"}
RULES = {
    "前提", "假设", "定义展开", "重写", "引理", "∀-I", "∀-E", "∃-I", "∃-E",
    "→-I", "→-E", "∧-I", "∧-E", "∨-I", "∨-E", "¬-I", "¬-E", "↔-I", "↔-E", "反证",
}
PLACEHOLDERS = re.compile(r"^(?:TODO|TBD|待补|显然|易证|众所周知|略)\s*$")


def _s(v) -> str:
    return v.strip() if isinstance(v, str) else ""


def _placeholder(v) -> bool:
    s = _s(v)
    return not s or bool(PLACEHOLDERS.match(s))


def empty_spec(atom: str, kind: str = "def", binders: list[dict] | None = None) -> dict:
    """生成一个全 TODO 的 spec 骨架；生成器/模型从这里开始填。"""
    typ = "theorem" if kind == "theorem" else "definition"
    return {
        "atom": atom,
        "type": typ,
        "claims": [],
        "prereqs": [],
        "definitional_choice": {
            "alternatives": [],
            "mathlib_choice": "TODO",
            "why": "TODO",
            "cost": "TODO",
        } if typ == "definition" else None,
        "hypotheses": [
            {"binder": b.get("name", f"b{i}"), "role": "TODO", "drop": "TODO", "witness": "TODO"}
            for i, b in enumerate(binders or [])
        ],
        "examples": [],
        "proof": {
            "provenance": "definition" if typ == "definition" else "reconstructed",
            "idea": "TODO",
            "steps": [],
        },
        "misconceptions": [],
        "exercises": [],
        "polish": {
            "thread": "TODO",
            "transitions": [],
            "terms": [],
            "open_loops": [],
        },
    }


def validate(spec: dict | None) -> dict[str, list[str]]:
    """按 E11–E16 分组返回违规；空 spec 每组一条「未接入」。"""
    groups: dict[str, list[str]] = {f"E{i}": [] for i in range(11, 17)}
    if not isinstance(spec, dict):
        for g in groups:
            groups[g].append("spec 未接入（Phase 1：规范见 docs/讲义生成规范.md）")
        return groups

    # ---------------- E11 claim ledger
    typ = spec.get("type")
    if typ not in TYPES:
        groups["E11"].append(f"type 必须是 {sorted(TYPES)}，得到 {typ!r}")
    claims = spec.get("claims")
    if not isinstance(claims, list) or not claims:
        groups["E11"].append("claims 不能为空")
    else:
        ids = set()
        facts = 0
        for i, c in enumerate(claims):
            if not isinstance(c, dict):
                groups["E11"].append(f"claims[{i}] 不是对象")
                continue
            cid, kind, text, src = _s(c.get("id")), _s(c.get("kind")), _s(c.get("text")), _s(c.get("source"))
            if not cid:
                groups["E11"].append(f"claims[{i}] 缺 id")
            elif cid in ids:
                groups["E11"].append(f"claim id 重复：{cid}")
            ids.add(cid)
            if kind not in CLAIM_KINDS:
                groups["E11"].append(f"{cid}: kind 必须是 {sorted(CLAIM_KINDS)}")
            if not text:
                groups["E11"].append(f"{cid}: text 为空")
            if not src:
                groups["E11"].append(f"{cid}: source 为空")
            if kind in FACT_KINDS:
                facts += 1
                if src in {"inference", "example", "I", "E"}:
                    groups["E11"].append(f"{cid}: {kind} 是事实 claim，source 不能是 {src!r}")
        if facts == 0:
            groups["E11"].append("至少要有 1 条 D/M/P 事实 claim")

    # ---------------- E12 examples
    ex = spec.get("examples")
    if not isinstance(ex, list) or not ex:
        groups["E12"].append("examples 不能为空（至少 1 个例子）")
    else:
        kinds = set()
        for i, e in enumerate(ex):
            if not isinstance(e, dict):
                groups["E12"].append(f"examples[{i}] 不是对象")
                continue
            k = _s(e.get("kind"))
            if k not in {"example", "non_example"}:
                groups["E12"].append(f"examples[{i}].kind 必须是 example/non_example")
            else:
                kinds.add(k)
            if _placeholder(e.get("note")):
                groups["E12"].append(f"examples[{i}].note 为空或占位")
        if "example" not in kinds:
            groups["E12"].append("缺少 example")
        if typ == "definition" and "non_example" not in kinds:
            groups["E12"].append("定义单元缺少 non_example（非例子最能暴露边界）")

    # ---------------- E13 hypotheses necessity
    hs = spec.get("hypotheses")
    if not isinstance(hs, list):
        groups["E13"].append("hypotheses 必须是数组")
    else:
        for i, h in enumerate(hs):
            if not isinstance(h, dict):
                groups["E13"].append(f"hypotheses[{i}] 不是对象")
                continue
            for k in ("binder", "role", "drop", "witness"):
                if _placeholder(h.get(k)):
                    groups["E13"].append(f"hypotheses[{i}].{k} 为空或占位")
            if _s(h.get("witness")) == _s(h.get("drop")):
                groups["E13"].append(f"hypotheses[{i}]: witness 不能等于 drop")

    # ---------------- E14 proof transparency
    pr = spec.get("proof")
    if not isinstance(pr, dict):
        groups["E14"].append("proof 必须是对象")
    else:
        prov = _s(pr.get("provenance"))
        if prov not in PROVENANCE:
            groups["E14"].append(f"proof.provenance 必须是 {sorted(PROVENANCE)}")
        if prov == "reconstructed":
            steps = pr.get("steps")
            if not isinstance(steps, list) or len(steps) < 2:
                groups["E14"].append("reconstructed 证明至少要有 2 步")
            else:
                for i, st in enumerate(steps):
                    if not isinstance(st, dict):
                        groups["E14"].append(f"proof.steps[{i}] 不是对象")
                        continue
                    if _placeholder(st.get("claim")):
                        groups["E14"].append(f"proof.steps[{i}].claim 为空或占位")
                    if _s(st.get("rule")) not in RULES:
                        groups["E14"].append(f"proof.steps[{i}].rule 不在白名单")
            if not _s(pr.get("idea")):
                groups["E14"].append("reconstructed 证明要有 idea（证明思路）")
        if prov == "sketch" and _placeholder(pr.get("idea")):
            groups["E14"].append("sketch 证明要有 idea")

    # ---------------- E15 exercises
    es = spec.get("exercises")
    if not isinstance(es, list) or not es:
        groups["E15"].append("exercises 不能为空（至少 1 题）")
    else:
        for i, e in enumerate(es):
            if not isinstance(e, dict):
                groups["E15"].append(f"exercises[{i}] 不是对象")
                continue
            prompt, ans, chk = _s(e.get("prompt")), _s(e.get("answer")), _s(e.get("checker"))
            if _placeholder(prompt):
                groups["E15"].append(f"exercises[{i}].prompt 为空或占位")
            if _placeholder(ans):
                groups["E15"].append(f"exercises[{i}].answer 为空或占位")
            if chk not in CHECKERS:
                groups["E15"].append(f"exercises[{i}].checker 必须是 {sorted(CHECKERS)}")
            if ans and prompt and len(ans) > 3 and ans in prompt:
                groups["E15"].append(f"exercises[{i}]: answer 不能直接出现在 prompt 里")
            if "复述定义" in prompt:
                groups["E15"].append(f"exercises[{i}]: 不要出「复述定义」题")

    # ---------------- E16 polish
    po = spec.get("polish")
    if not isinstance(po, dict):
        groups["E16"].append("polish 必须是对象（润色是独立环节）")
    else:
        if _placeholder(po.get("thread")):
            groups["E16"].append("polish.thread 为空或占位：要写本讲的一条主线")
        tr = po.get("transitions")
        if not isinstance(tr, list) or len(tr) < 3:
            groups["E16"].append("polish.transitions 至少 3 条（每节的开头过渡）")
        else:
            for i, t in enumerate(tr):
                if _placeholder(t):
                    groups["E16"].append(f"polish.transitions[{i}] 为空或占位")
        terms = po.get("terms")
        if not isinstance(terms, list) or len(terms) < 3:
            groups["E16"].append("polish.terms 至少 3 个（首次出现的术语/记号）")
        ol = po.get("open_loops")
        if ol is not None and not isinstance(ol, list):
            groups["E16"].append("polish.open_loops 必须是数组")

    return groups


def lint_unit(unit: dict) -> dict[str, list[str]]:
    return validate(unit.get("spec") if isinstance(unit, dict) else None)
