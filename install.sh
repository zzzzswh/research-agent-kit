#!/usr/bin/env bash
# install.sh — 把 research-kit 装进一个项目
#
#   bash install.sh <项目目录> [--claude] [--antigravity] [--init]
#     --claude       项目内安装给 Claude Code：.claude/skills、.claude/commands、.claude/hooks + .claude/settings.json
#                    （也可以不用它，改用插件：/plugin marketplace add zzzzswh/research-agent-kit
#                      然后 /plugin install research-kit@research-agent-kit）
#     --antigravity  安装给 Antigravity：.agents/skills、.agents/workflows（并建 .agent → .agents 软链兼容旧目录名）
#     --init         项目还没有骨架时：AGENTS.md、CLAUDE.md、docs/{ROADMAP,PIPELINE,SCIENCE}.md、docs/components/、
#                    paper/、tools/（已存在的文件一律不覆盖）
# 重复运行是安全的：skills / commands / workflows 每次覆盖成 kit 的最新版，项目自己的文件不动。
set -euo pipefail
KIT="$(cd "$(dirname "$0")" && pwd)"
[ $# -ge 1 ] || { sed -n '2,12p' "$0"; exit 2; }
PROJ="$(cd "$1" && pwd)"; shift
CLAUDE=0; AG=0; INIT=0
for a in "$@"; do case "$a" in --claude) CLAUDE=1;; --antigravity) AG=1;; --init) INIT=1;; *) echo "未知参数 $a"; exit 2;; esac; done
[ $((CLAUDE + AG + INIT)) -gt 0 ] || { echo "至少给一个：--claude / --antigravity / --init"; exit 2; }

copy_skills() {  # $1 = 目标 skills 目录
  mkdir -p "$1"
  for s in "$KIT"/plugin/skills/*/; do n=$(basename "$s"); rm -rf "$1/$n"; cp -r "$s" "$1/$n"; done
}
noclobber() {  # $1 源 $2 目标
  if [ -e "$2" ]; then echo "  已存在，跳过：${2#$PROJ/}"; else mkdir -p "$(dirname "$2")"; cp -r "$1" "$2"; echo "  新建：${2#$PROJ/}"; fi
}

if [ $CLAUDE = 1 ]; then
  echo "[Claude Code]"
  copy_skills "$PROJ/.claude/skills"
  mkdir -p "$PROJ/.claude/commands" "$PROJ/.claude/hooks"
  cp "$KIT"/plugin/commands/*.md "$PROJ/.claude/commands/"
  cp "$KIT"/plugin/hooks/*.py "$PROJ/.claude/hooks/"
  if [ -e "$PROJ/.claude/settings.json" ]; then
    echo "  .claude/settings.json 已存在，没有改动。请手动加入钩子（见 $KIT/plugin/hooks/hooks.json，"
    echo "  把 \${CLAUDE_PLUGIN_ROOT}/hooks 换成 \$CLAUDE_PROJECT_DIR/.claude/hooks）"
  else
    sed 's#\${CLAUDE_PLUGIN_ROOT}/hooks#$CLAUDE_PROJECT_DIR/.claude/hooks#g' "$KIT/plugin/hooks/hooks.json" > "$PROJ/.claude/settings.json"
    echo "  新建：.claude/settings.json（钩子）"
  fi
  echo "  skills、commands（/status /diagnose /card /packet /wrapup）、hooks 已装好"
fi

if [ $AG = 1 ]; then
  echo "[Antigravity]"
  copy_skills "$PROJ/.agents/skills"
  mkdir -p "$PROJ/.agents/workflows"
  cp "$KIT"/plugin/commands/*.md "$PROJ/.agents/workflows/"
  [ -e "$PROJ/.agent" ] || ln -s .agents "$PROJ/.agent"
  echo "  skills、workflows（/status /diagnose /card /packet /wrapup）已装好；Antigravity 直接读 AGENTS.md"
fi

if [ $INIT = 1 ]; then
  echo "[项目骨架]"
  noclobber "$KIT/templates/AGENTS.template.md" "$PROJ/AGENTS.md"
  noclobber "$KIT/templates/CLAUDE.template.md" "$PROJ/CLAUDE.md"
  for f in ROADMAP.md PIPELINE.md SCIENCE.md pipeline.yaml; do noclobber "$KIT/templates/docs/$f" "$PROJ/docs/$f"; done
  noclobber "$KIT/templates/docs/components/_TEMPLATE.md" "$PROJ/docs/components/_TEMPLATE.md"
  noclobber "$KIT/templates/paper/PAPER.md" "$PROJ/paper/PAPER.md"
  mkdir -p "$PROJ/paper/draft" "$PROJ/paper/figs" "$PROJ/docs/records"
  for t in pipeline.py check_links.py; do noclobber "$KIT/tools/$t" "$PROJ/tools/$t"; done
  for t in TASK_CARD.md EVIDENCE_PACKET.md; do noclobber "$KIT/templates/$t" "$PROJ/templates/$t"; done
fi
echo "完成。可选：在项目里建 .rak/gpus（如 \"0,1\"）让钩子强制只用这些卡；.rak/protect 一行一个受保护目录。"
