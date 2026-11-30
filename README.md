# research-agent-kit v3：人定方向、AI 推进、以图为证的科研协作框架

一句话：**人负责立意、看图判断、拍板；AI 负责写组件、搭 pipeline、设计测试、推进迭代；所有判断以图为证；每次改动先看对上下游的影响。**
来自一个真实项目（初至拾取 benchmark 数据集，`examples/fb-dataset.md`）里反复踩坑后整理出的做法。

## 装上之后得到什么

| 载体 | 是什么 | 本 kit 提供 | 谁读 |
|---|---|---|---|
| **AGENTS.md** | 常驻规则，每次必读 | 模板 `templates/AGENTS.template.md`：读取顺序、服务器规则、分工、文档放哪 | Claude Code（经 CLAUDE.md 引入）、Antigravity、Codex、Cursor |
| **Skills** | 按需加载的做法（Agent Skills 开放标准：SKILL.md + 可选脚本与参考） | `research-loop` 研究循环 · `impact-report` 改动影响报告 · `figure-first` 先看图 · `evidence-packet` 证据包 · `task-card` 任务卡 · `failure-to-claim` 失败模式→论点 · `paper-writing` · `auto-drive` | 两边都能用 |
| **命令 / workflow** | 人主动触发的流程 | `/status` 现状 · `/diagnose` 诊断表 · `/card` 任务卡 · `/packet` 证据包 · `/wrapup` 收工 | Claude Code（commands）、Antigravity（workflows），同一份文件 |
| **钩子** | 硬拦截，做了就拦 | 拦 `git push`、改历史、`git add -A`、删受保护的数据目录、用了不许用的 GPU；开工时提醒读取顺序 | Claude Code |
| **模板** | 项目骨架 | `docs/{ROADMAP,PIPELINE,SCIENCE}.md`、`docs/components/`、`paper/`、任务卡、证据包 | 人和 AI |
| **工具** | 小脚本 | `tools/pipeline.py`（YAML 版 pipeline：检查、渲染、列下游）、`tools/check_links.py`（断链） | 人和 AI |

为什么这样分层、各工具读哪里：`docs/DESIGN.md`。三方分工与出场规则：`docs/ROLES.md`。

## 安装

**Claude Code（插件，推荐）**
```
/plugin marketplace add zzzzswh/research-agent-kit
/plugin install research-kit@research-agent-kit
```

**项目内安装（Claude Code 和 / 或 Antigravity）**
```bash
git clone https://github.com/zzzzswh/research-agent-kit.git ~/research-agent-kit
bash ~/research-agent-kit/install.sh <项目目录> --antigravity          # .agents/skills + .agents/workflows
bash ~/research-agent-kit/install.sh <项目目录> --claude               # .claude/skills + commands + hooks（不用插件时）
bash ~/research-agent-kit/install.sh <项目目录> --init                 # 新项目：AGENTS.md、CLAUDE.md、docs 骨架、paper/、tools/（不覆盖已有文件）
```
重复运行会把 skills、命令更新到 kit 的最新版，不动项目自己的文件。

**可选**：项目里建 `.rak/gpus`（如 `0,1`）让钩子强制只用这些卡；`.rak/protect` 一行一个受保护目录（默认 `runs real data`）；`.rak/off` 临时关掉钩子。

## 依赖

Python ≥ 3.10；`tools/pipeline.py` 读 YAML 时需要 PyYAML（`pip install pyyaml`），也可以把 pipeline 写成 `.json`。

## 一天怎么用

1. 开工：`/status`，看各条线卡在哪。
2. 让 AI 写组件 / 搭 pipeline；改 pipeline 前它会出影响报告，你批准。
3. 交给本地 agent 跑：`/card` 写任务卡，它照卡执行，交证据包（`/packet`）。
4. 测试回来：看图，`/diagnose` 起草诊断表，你改，一次只挑 1~2 个去测。
5. 收工：`/wrapup` 更新 ROADMAP，把新的认识记进 SCIENCE。

## 开发本 kit

规则见本仓库的 `AGENTS.md`。测试：`python -m unittest discover -s tests -v`。一条规则只有在第二个项目里再次被需要时，才从项目搬进 kit（`docs/DESIGN.md` 第 4 节）。
