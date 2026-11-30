# PIPELINE：总图 → 组件 → 代码

> 拿到任何任务，先在这里找到它在哪一环、上下游是什么；结果不对时沿总图往上游查。
> 机器可读版本：`docs/pipeline.yaml`（`python tools/pipeline.py validate|render|impact`）。

## 1. 总图

```mermaid
flowchart LR
  A[(原始数据)] -->|E1| B[(数据集)]
  B -->|E2 训练| C[(模型)]
  C -->|E3 评测| D[(结果)]
  D -->|E4| P[(论文)]
```

| 环节 | 输入 → 输出 | 说明书 | 前置 | 状态 |
|---|---|---|---|---|

## 2. 组件树

- **E1 <名>** → [`components/E1_<名>.md`](components/_TEMPLATE.md)：`<代码路径>`

## 3. 改动影响速查

| 改动 | 下游要重做 | 其他线 |
|---|---|---|
