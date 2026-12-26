"""全声明索引：module → declarations → refs。

来源：
- `.ilean`：decls（cmd/sig 范围）+ references（usage 边，layer=M）；
- `source.parse_module`：声明 kind / 源码 block / generated 归属；
- 缺失 `.ilean` 时退化为 source blocks（provenance=source_fallback）。

这不是内容 facts 源，而是 graph/status 的结构信号源。
"""

from __future__ import annotations

import collections
import json
from pathlib import Path

from . import branch_spec, config, ilean, source


def _blocks_by_line(module: str) -> tuple[list[dict], dict[str, dict]]:
    s = source.parse_module(module)
    blocks = s.get("blocks", [])
    names: dict[str, dict] = {}
    for b in blocks:
        for n in [b.get("qualname"), b.get("name")]:
            if n:
                names[n] = b
        for n in b.get("generated", []):
            names.setdefault(n, b)
    return blocks, names


def _block_at(blocks: list[dict], line1: int) -> dict | None:
    for b in blocks:
        if (b.get("start") or 0) <= line1 <= (b.get("end") or 0):
            return b
    return None


def _cmd_start(cmd) -> int | None:
    if not cmd:
        return None
    first = cmd[0]
    if isinstance(first, (tuple, list)):
        return int(first[0])
    return int(first)


def _key(module: str, name: str) -> str:
    return f"{module}::{name}"


def build(pack: str) -> dict:
    modules = branch_spec.load(pack)["modules"]
    decls: dict[str, dict] = {}
    refs: list[dict] = []
    module_prov: dict[str, str] = {}
    for module in modules:
        blocks, direct = _blocks_by_line(module)
        d = ilean.load(module)
        if d and d.get("decls"):
            module_prov[module] = "ilean"
            decl_map = ilean.declarations(module)
            for name, info in decl_map.items():
                b = direct.get(name)
                if b is None and info.get("cmd"):
                    start = _cmd_start(info["cmd"])
                    b = _block_at(blocks, start + 1) if start is not None else None
                kind = (b or {}).get("kind") or "unknown"
                generated = b is not None and name not in {
                    x for x in [b.get("qualname"), b.get("name")] if x
                }
                key = _key(module, name)
                decls[key] = {
                    "key": key,
                    "name": name,
                    "module": module,
                    "kind": kind,
                    "generated": bool(generated),
                    "block_id": (b or {}).get("block_id"),
                    "source_block": (b or {}).get("start"),
                    "cmd": list(info.get("cmd") or []),
                    "sig": list(info.get("sig") or []),
                    "refs_out": [],
                    "used_by": [],
                }
            # `.ilean` 可能漏掉 protected irreducible_def / 特殊声明：
            # 用源码 block 补齐“没有任何 ilean 声明落点”的 block。
            covered_lines = set()
            for info in decl_map.values():
                start = _cmd_start(info.get("cmd"))
                if start is not None:
                    covered_lines.add(start + 1)
            for b in blocks:
                if any((b.get("start") or 0) <= ln <= (b.get("end") or 0)
                       for ln in covered_lines):
                    continue
                names = [b.get("qualname") or b.get("name")]
                names += list(b.get("generated") or [])
                for name in names:
                    if not name:
                        continue
                    key = _key(module, name)
                    if key in decls:
                        continue
                    decls[key] = {
                        "key": key, "name": name, "module": module,
                        "kind": b.get("kind") or "unknown",
                        "generated": name not in {b.get("qualname"), b.get("name")},
                        "block_id": b.get("block_id") or f"L{b.get('start')}-{b.get('end')}",
                        "source_block": b.get("start"),
                        "cmd": [b.get("start"), b.get("end")],
                        "sig": [], "refs_out": [], "used_by": [],
                    }
            for e in ilean.edges(module):
                src = _key(module, e["src"])
                if src not in decls:
                    continue
                dst = _key(e.get("dst_module") or module, e["dst"])
                refs.append({"src": src, "dst": dst, "dst_module": e.get("dst_module"),
                             "dst_name": e["dst"], "layers": e.get("layers", [])})
        else:
            module_prov[module] = "source_fallback"
            for b in blocks:
                names = [b.get("qualname") or b.get("name")]
                names += list(b.get("generated") or [])
                for name in names:
                    if not name:
                        continue
                    key = _key(module, name)
                    decls[key] = {
                        "key": key, "name": name, "module": module,
                        "kind": b.get("kind") or "unknown",
                        "generated": name not in {b.get("qualname"), b.get("name")},
                        "block_id": b.get("block_id"), "source_block": b.get("start"),
                        "cmd": [b.get("start"), b.get("end")],
                        "sig": [], "refs_out": [], "used_by": [],
                    }

    # 挂边；dst 不存在时保留 dst_key（跨 module 可能不在 selected set）
    by_key = decls
    for e in refs:
        src, dst = e["src"], e["dst"]
        if src not in by_key:
            continue
        by_key[src]["refs_out"].append({"dst": dst, "dst_module": e.get("dst_module"),
                                        "dst_name": e.get("dst_name"),
                                        "layers": e.get("layers", [])})
        if dst in by_key:
            by_key[dst]["used_by"].append(src)

    # 去重
    for d in decls.values():
        d["refs_out"] = list({json.dumps(x, sort_keys=True): x for x in d["refs_out"]}.values())
        d["used_by"] = sorted(set(d["used_by"]))

    counts = collections.Counter(d["kind"] for d in decls.values())
    return {
        "pack": pack,
        "modules": modules,
        "module_provenance": module_prov,
        "decl_count": len(decls),
        "kind_counts": dict(counts),
        "generated_count": sum(1 for d in decls.values() if d["generated"]),
        "ref_count": len(refs),
        "decls": decls,
    }


def save(pack: str) -> Path:
    d = build(pack)
    p = config.pack_dir(pack) / "decls.json"
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def load(pack: str) -> dict | None:
    p = config.pack_dir(pack) / "decls.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def validate(d: dict) -> list[str]:
    errs = []
    keys = set((d.get("decls") or {}).keys())
    for k, x in (d.get("decls") or {}).items():
        if not x.get("name") or not x.get("module"):
            errs.append(f"{k}: 缺 name/module")
        for e in x.get("refs_out", []):
            if e.get("dst") not in keys and not e.get("dst_module"):
                errs.append(f"{k}: 悬挂引用 {e.get('dst')}")
    return errs
