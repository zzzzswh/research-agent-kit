"""tools/pipeline.py — pipeline 的机器可读形式：检查、渲染成 mermaid、列出某环变动后的下游

YAML 顶层 `nodes:`，每个节点：id（全局唯一）、name、status（todo / doing / done / blocked）、
可选 after（依赖的节点 id 列表）、可选 children（同样结构的子节点）。

  python tools/pipeline.py validate docs/pipeline.yaml
  python tools/pipeline.py render   docs/pipeline.yaml > docs/pipeline.mmd
  python tools/pipeline.py impact   docs/pipeline.yaml D2      # D2 变了，哪些要跟着重做

影响规则：B 的 after 里有 A，则 B 受 A 影响；子节点变动时父节点受影响；影响可传递。
"""
from __future__ import annotations

import sys
from pathlib import Path

STATUSES = ("todo", "doing", "done", "blocked")


def load(path) -> dict:
    """读 YAML（需要 PyYAML）；文件后缀是 .json 时按 JSON 读，不需要额外依赖。"""
    text = Path(path).read_text(encoding="utf-8")
    if str(path).endswith(".json"):
        import json
        return json.loads(text) or {"nodes": []}
    try:
        import yaml
    except ImportError:
        raise SystemExit("读 YAML 需要 PyYAML：pip install pyyaml（或者把 pipeline 写成 .json）")
    return yaml.safe_load(text) or {"nodes": []}


def flatten(p: dict) -> list[dict]:
    """深度优先列出所有节点（父在前、子紧随其后），每个节点多一个键 parent。"""
    out: list[dict] = []

    def walk(nodes, parent):
        for n in nodes or []:
            d = dict(n)
            d["parent"] = parent
            out.append(d)
            walk(n.get("children"), n["id"])

    walk(p.get("nodes"), None)
    return out


def validate(p: dict) -> list[str]:
    flat = flatten(p)
    ids = {n["id"] for n in flat}
    errs, seen = [], set()
    for n in flat:
        if n["id"] in seen:
            errs.append(f"重复的 id：{n['id']}")
        seen.add(n["id"])
        if n.get("status") not in STATUSES:
            errs.append(f"{n['id']} 的 status 不合法：{n.get('status')}（只能是 {' / '.join(STATUSES)}）")
        for a in n.get("after") or []:
            if a not in ids:
                errs.append(f"{n['id']} 的 after 指向不存在的节点：{a}")
    graph = {n["id"]: [a for a in (n.get("after") or []) if a in ids] for n in flat}
    color: dict[str, int] = {}

    def has_cycle(u) -> bool:
        color[u] = 1
        for v in graph.get(u, []):
            if color.get(v) == 1 or (color.get(v) is None and has_cycle(v)):
                return True
        color[u] = 2
        return False

    if any(color.get(u) is None and has_cycle(u) for u in graph):
        errs.append("after 依赖有环")
    return errs


def downstream(p: dict, node_id: str) -> list[str]:
    flat = flatten(p)
    if node_id not in {n["id"] for n in flat}:
        raise KeyError(node_id)
    dep: dict[str, set] = {}
    for n in flat:
        for a in n.get("after") or []:
            dep.setdefault(a, set()).add(n["id"])
        if n["parent"]:
            dep.setdefault(n["id"], set()).add(n["parent"])
    out, stack = set(), [node_id]
    while stack:
        for v in dep.get(stack.pop(), ()):
            if v not in out and v != node_id:
                out.add(v)
                stack.append(v)
    return sorted(out)


def to_mermaid(p: dict) -> str:
    lines = ["flowchart LR"]
    colors = {"todo": "#eeeeee", "doing": "#fff3c4", "done": "#cdeccd", "blocked": "#f6c6c6"}
    for s in STATUSES:
        lines.append(f"  classDef {s} fill:{colors[s]}")

    def walk(nodes, ind):
        for n in nodes or []:
            if n.get("children"):
                lines.append(f'{ind}subgraph {n["id"]}["{n["name"]}"]')
                walk(n["children"], ind + "  ")
                lines.append(f"{ind}end")
            else:
                lines.append(f'{ind}{n["id"]}["{n["name"]}"]')

    walk(p.get("nodes"), "  ")
    for n in flatten(p):
        for a in n.get("after") or []:
            lines.append(f"  {a} --> {n['id']}")
        lines.append(f"  class {n['id']} {n['status']}")
    return "\n".join(lines)


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if len(a) < 2 or a[0] not in ("validate", "render", "impact") or (a[0] == "impact" and len(a) < 3):
        print(__doc__)
        return 2
    p = load(a[1])
    if a[0] == "validate":
        errs = validate(p)
        print("\n".join(errs) if errs else "ok")
        return 1 if errs else 0
    if a[0] == "render":
        print(to_mermaid(p))
        return 0
    print("\n".join(downstream(p, a[2])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
