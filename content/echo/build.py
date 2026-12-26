"""把探针输出 + 文档层装配成 atoms.json（单一事实源的一部分）。"""

from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path

from . import config, docs


def now() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def build_atoms(pack: str, probe: dict) -> dict:
    """probe = run_probe(...) 的结果；输出 pack 的 atoms.json 结构。"""
    nodes = {n["name"]: n for n in probe["nodes"]}
    raw_edges = [e for e in probe["edges"] if e["src"] in nodes and e["dst"] in nodes]
    merged: dict[tuple[str, str], set[str]] = {}
    for e in raw_edges:
        layers = e.get("layers") or ([e["layer"]] if "layer" in e else [])
        merged.setdefault((e["src"], e["dst"]), set()).update(layers)
    edges = [
        {"src": s, "dst": d, "layers": sorted(ls)}
        for (s, d), ls in merged.items()
    ]
    layer_stats: dict[str, int] = {}
    for e in edges:
        k = "+".join(e["layers"]) or "?"
        layer_stats[k] = layer_stats.get(k, 0) + 1
    prereqs: dict[str, list[dict]] = {k: [] for k in nodes}
    downstream: dict[str, list[str]] = {k: [] for k in nodes}
    why_text = {
        "A+B": "签名与证明都用到（A∩B）",
        "A": "签名里出现（A）",
        "B": "证明体引用（B）",
    }
    for e in edges:
        key = "+".join(e["layers"])
        why = why_text.get(key, "未分层")
        prereqs[e["src"]].append({"atom": e["dst"], "layers": e["layers"], "why": why})
        downstream[e["dst"]].append(e["src"])

    atoms = []
    for name, n in nodes.items():
        d = docs.decl_docs(n["module"], name)
        atom = {
            "id": name,
            "fqn": name,
            "module": n["module"],
            "kind": n["kind"],
            "sig_hash": "u64:" + n["sigHash"],
            "rank": n["rank"],
            "bundle": n["module"],
            "binders": n.get("binders", []),
            "is_instance": bool(n.get("isInstance", False)),
            "prereqs": sorted(prereqs[name], key=lambda x: ("+".join(x["layers"]), x["atom"])),
            "downstream": {"count": len(downstream[name]), "scope": "closure", "sample": sorted(downstream[name])[:5]},
            "doc": d,
            "doc_debt": d["docstring"] is None,
            "nl": {"term": "", "one_line": ""},
            "status": "unwritten",
        }
        atoms.append(atom)
    atoms.sort(key=lambda a: (a["rank"], a["fqn"]))
    return {
        "pack": pack,
        "built_at": now(),
        "probe": {
            "lean_project": probe.get("lean_project"),
            "depth": probe["depth"],
            "seeds": probe["seeds"],
            "elapsed_s": probe.get("elapsed_s"),
            "capped": probe.get("capped", False),
        },
        "atoms": atoms,
        "layer_stats": layer_stats,
        "edges": sorted(edges, key=lambda e: (e["src"], e["dst"])),
    }


def save_atoms(pack: str, data: dict) -> Path:
    p = config.pack_dir(pack) / "atoms.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def load_atoms(pack: str) -> dict:
    p = config.pack_dir(pack) / "atoms.json"
    return json.loads(p.read_text(encoding="utf-8"))
