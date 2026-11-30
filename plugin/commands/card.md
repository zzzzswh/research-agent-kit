---
description: 为一件要交给本地 agent 执行的事写任务卡（目标、步骤、验收测试、轮数上限、停止条件、产出）
---

要做的事：$ARGUMENTS

按 `task-card` skill 写一张任务卡，存到 `docs/cards/CARD-<编号>.md`（编号接着已有的往下排），模板 `templates/TASK_CARD.md`。
- 先在 `docs/PIPELINE.md` 上定位这件事，写明上游依赖与下游影响；涉及 pipeline 改动的，先按 `impact-report` 出影响报告。
- 写代码的任务：先写验收测试，并说明你是否已用参考实现跑通。
- 验收标准与停止条件写在步骤之前。
