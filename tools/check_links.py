"""tools/check_links.py — 检查仓库里 Markdown 的相对链接有没有断（docs 改名、搬家之后跑一次）

  python tools/check_links.py [根目录]      # 默认当前目录；有断链时退出码 1
跳过 .git、.venv、node_modules、runs。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP = {".git", ".venv", "node_modules", "runs"}
LINK = re.compile(r"\]\(([^)#\s]+)(#[^)]*)?\)")


def broken(root: Path) -> list[str]:
    out = []
    for p in root.rglob("*.md"):
        if any(part in SKIP for part in p.relative_to(root).parts):
            continue
        for m in LINK.finditer(p.read_text(encoding="utf-8", errors="replace")):
            tgt = m.group(1)
            if "://" in tgt or tgt.startswith("mailto:"):
                continue
            if not (p.parent / tgt).exists():
                out.append(f"{p.relative_to(root)}: {tgt}")
    return out


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    root = Path(a[0] if a else ".").resolve()
    bad = broken(root)
    print("\n".join(bad) if bad else "断链 0 处")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
