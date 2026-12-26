"""`.ilean` 归档读取：模块 → 声明范围 / 引用边。

A/B 分层的正确取法（旧仓已验证，两件套）：
1. `.ilean` 提供 references（usage 位置 + host）与 decls（**cmdStart** 等）；
2. parse-only 的 `SigRanges` 探针（`probes/SigRanges.lean`）按 cmdStart 对齐，
   给出每个声明的**签名区间**（`declSig` / `optDeclSig` 的源码范围）；
3. usage 位置 ∈ 签名区间 ⟹ A，否则 B。
   只拿 `.ilean` 的 `decls` 当签名范围是错的：那 8 个数里第三/四对是**声明名**的区间。

限制（实测）：
- 覆盖 7,371/8,624 模块（85%）；分支闭包里的覆盖率更低（lib-topology：56/121 = 46%），
  且缺的常是 `Algebra.Group.Defs`、`Topology/Defs/Filter` 这类基础模块。
- mathlib 源码 parse-only 会有解析错误（56 模块里 30 个报错），缺 sig range 的声明会退化为 B/M。
  所以它只能当快路径与旁证；`Environment` 探针（A/B + 实例 + 签名哈希）才是权威。
"""

from __future__ import annotations

import json
from pathlib import Path

from . import config

Pair = tuple[int, int]


def path_of(module: str, root: Path | None = None) -> Path | None:
    root = root or config.ILEAN_DIR
    p = root / (module.replace(".", "/") + ".ilean")
    return p if p.exists() else None


def has_module(module: str) -> bool:
    return path_of(module) is not None


def load(module: str) -> dict | None:
    p = path_of(module)
    if p is None:
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def _pair(v, i: int) -> Pair:
    return (int(v[i]), int(v[i + 1]))


def declarations(module: str) -> dict[str, dict]:
    """{声明名: {cmd: (start, end), sig: (start, end)}}（LSP 0-based）。"""
    d = load(module)
    if not d:
        return {}
    out = {}
    for name, v in (d.get("decls") or {}).items():
        v = list(v)
        if len(v) >= 8:
            out[name] = {"cmd": (_pair(v, 0), _pair(v, 2)), "sig": (_pair(v, 4), _pair(v, 6))}
        elif len(v) >= 4:
            out[name] = {"cmd": (_pair(v, 0), _pair(v, 2)), "sig": None}
    return out


def _ref_ident(key: str) -> tuple[str, str]:
    inner = json.loads(key)
    for tag, (mk, nk) in (("c", ("m", "n")), ("f", ("m", "i"))):
        if tag in inner and isinstance(inner[tag], dict):
            return inner[tag].get(mk, "?"), inner[tag].get(nk, "?")
    raise ValueError(f"未知 RefIdent: {key!r}")


def _in(p: Pair, rng: tuple[Pair, Pair]) -> bool:
    return rng[0] <= p < rng[1]


def edges(module: str, ranges: dict | None = None) -> list[dict]:
    """模块内的边：{src, dst, dst_module, layer}。

    layer = A（签名内）/ B（正文）/ M（没有签名范围，无法分层）。
    `.ilean` 自带的 `decls` 只给声明名区间，**不能**当签名范围；
    要分 A/B 必须传 `ranges`（来自 parse-only 的 SigRanges 探针，旧仓已验证的取法）。
    """
    d = load(module)
    if not d:
        return []
    decls = declarations(module)
    agg: dict[tuple[str, str, str], set[str]] = {}
    for key, val in (d.get("references") or {}).items():
        defmod, name = _ref_ident(key)
        for u in val.get("usages") or []:
            if len(u) < 5:
                continue
            pos = (int(u[0]), int(u[1]))
            host = u[4]
            layer = "M"
            info = decls.get(host)
            if info:
                cmd = info["cmd"][0]
                rng = (ranges or {}).get((module, cmd[0], cmd[1]))
                if rng:
                    sig = ((int(rng[0]["line"]), int(rng[0]["col"])),
                           (int(rng[1]["line"]), int(rng[1]["col"])))
                    layer = "A" if _in(pos, sig) else "B"
            agg.setdefault((host, name, defmod), set()).add(layer)
    return [
        {"src": s, "dst": t, "dst_module": m, "layers": sorted(ls)}
        for (s, t, m), ls in agg.items()
    ]


def decl_edges(module: str, fqn: str, ranges: dict | None = None) -> list[dict]:
    return [e for e in edges(module, ranges) if e["src"] == fqn]


def coverage(modules: list[str]) -> dict:
    have = [m for m in modules if has_module(m)]
    return {"total": len(modules), "have": len(have), "missing": [m for m in modules if m not in have]}
