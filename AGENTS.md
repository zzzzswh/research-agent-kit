# AGENTS.md — 开发 research-agent-kit 本身的约定

> 这是 kit 仓库自己的规则。给其他项目用的模板在 `templates/AGENTS.template.md`。

1. **改了什么就跑测试**：`python -m unittest discover -s tests -v`，全部通过才提交——命令写成 `测试 && git commit`，测试不过就不会提交。依赖：Python ≥ 3.10、PyYAML（只有 `tools/pipeline.py` 读 YAML 时需要）。
2. **skill 只写一份**（`plugin/skills/`，Agent Skills 开放标准），Claude Code 与 Antigravity 共用；命令与 workflow 共用 `plugin/commands/`，由 `install.sh` 放到各自目录。
3. **一条规则进 kit 的条件**：在至少一个项目里试行过，并在 `examples/` 的案例里写明"这条规则是被哪个坑逼出来的"。只出现过一次的经验留在那个项目里。
4. **skill 要短**：SKILL.md 只写做法与判据；长的参考放同目录的 `references/`，按需加载。description 写清"什么时候调用"。
5. **钩子只拦真正危险、规则明确的操作**，并且可以用 `.rak/off` 关掉；拦截理由要能让 AI 读懂并改正。
6. **版本**：改动 skills / 命令 / 钩子时更新 `plugin/.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json` 的 version。
7. 不 `git push`；push 由维护者执行。
