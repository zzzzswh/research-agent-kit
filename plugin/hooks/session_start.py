"""plugin/hooks/session_start.py — Claude Code SessionStart 钩子：开工时提醒读取顺序，并把 ROADMAP 的"正在运行与等决定"带进上下文"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    try:
        root = Path(json.load(sys.stdin).get("cwd") or ".")
    except Exception:
        root = Path(".")
    lines = ["[research-kit] 开工顺序：AGENTS.md → 人的问题 → docs/PIPELINE.md → docs/ROADMAP.md（各条线、当前里程碑）→ 相关组件说明书。"]
    rm = root / "docs" / "ROADMAP.md"
    if rm.exists():
        t = rm.read_text(encoding="utf-8")
        i = t.find("正在运行")
        if i >= 0:
            lines.append("ROADMAP 摘录（正在运行与等决定，核实后再引用）：")
            lines.append(t[i:i + 1200].strip())
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
