"""plugin/hooks/guard.py — Claude Code PreToolUse 钩子：在 Bash 命令执行前硬拦截几类危险操作

拦截（退出码 2，stderr 的理由会反馈给 Claude）：
  1. git push、改历史（reset --hard、push --force、rebase）——push 由人执行；
  2. git add -A / git add . / git add --all——提交要写明具体文件；
  3. rm -r / rm -rf 落在受保护目录（默认 runs/ real/ data/，可在 .rak/protect 里一行一个改）——先 mv 到 _old*，由人删；
  4. CUDA_VISIBLE_DEVICES 用了不允许的卡（只在 .rak/gpus 存在时检查，内容如 "0,1"）。
不拦截时什么也不输出、退出码 0。项目里放一个 .rak/off 文件可整体关掉。
"""
from __future__ import annotations

import json
import re
import shlex
import sys
from pathlib import Path

DEFAULT_PROTECT = ("runs", "real", "data")


def _protected(root: Path) -> tuple[str, ...]:
    f = root / ".rak" / "protect"
    if f.exists():
        return tuple(l.strip().strip("/") for l in f.read_text().splitlines() if l.strip() and not l.startswith("#"))
    return DEFAULT_PROTECT


def _allowed_gpus(root: Path) -> set[str] | None:
    f = root / ".rak" / "gpus"
    return {g.strip() for g in f.read_text().replace("\n", ",").split(",") if g.strip()} if f.exists() else None


def check(cmd: str, root: Path) -> str | None:
    """返回拦截理由；放行返回 None。"""
    if (root / ".rak" / "off").exists():
        return None
    c = " ".join(cmd.split())
    if re.search(r"\bgit\s+push\b", c):
        return "git push 由人执行（AGENTS：不 push）。请把要提交的内容说明给人。"
    if re.search(r"\bgit\s+(reset\s+--hard|rebase\b|commit\s+--amend)", c) or re.search(r"\bpush\s+(-f|--force)", c):
        return "不改历史（reset --hard / rebase / amend / force）。需要的话请先问人。"
    if re.search(r"\bgit\s+add\s+(-A|--all|\.)(\s|$|;|&)", c):
        return "提交要写明具体文件，不用 git add -A / git add .。"
    for seg in re.split(r"[;&|]+", cmd):
        try:
            tok = shlex.split(seg)
        except ValueError:
            tok = seg.split()
        if tok and tok[0] == "rm" and any(t.startswith("-") and "r" in t.lower() for t in tok[1:]):
            for t in tok[1:]:
                if t.startswith("-"):
                    continue
                parts = Path(t).parts
                rel = parts[1:] if parts and parts[0] in ("/", ".") else parts
                if any(p in _protected(root) for p in rel[:2]):
                    return f"不删数据目录（{t}）：先 mv 到 _old* 目录，由人删。"
    gpus = _allowed_gpus(root)
    if gpus is not None:
        for m in re.finditer(r"CUDA_VISIBLE_DEVICES=([\"']?)([\d,\s]+)\1", cmd):
            used = {g.strip() for g in m.group(2).split(",") if g.strip()}
            if not used <= gpus:
                return f"只能用 GPU {','.join(sorted(gpus))}（.rak/gpus），命令里用了 {','.join(sorted(used))}。"
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    if data.get("tool_name") != "Bash":
        return 0
    cmd = (data.get("tool_input") or {}).get("command", "")
    reason = check(cmd, Path(data.get("cwd") or ".").resolve())
    if reason:
        print(f"[research-kit guard] 已拦截：{reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
