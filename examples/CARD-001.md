# CARD-001：实现 pipeline 工具 `tools/pipeline.py`，通过验收测试

> 格式示范：v3 已内置 `tools/pipeline.py`，这张卡保留下来，作为"大脑写验收测试、手照卡执行"的任务卡例子。

- 下达：大脑（Claude，对话），2026-11-30；执行：手（Antigravity）；审：H.Wu
- 地图位置：research-agent-kit 的工具层；下游：impact-report skill 用它列下游节点

## 目标
pipeline 写成 YAML（人读渲染出来的图，机器读文件），提供三个命令：检查（validate）、渲染成 mermaid（render）、列出某节点变动后受影响的下游（impact）。

## 步骤（照做，不加不减）
1. 在仓库根目录新建分支：`git checkout -b card-001`
2. 把随卡附带的 zip 解压到仓库根目录（会新增 `docs/ROLES.md`、`templates/`、`tests/test_pipeline.py`、`docs/pipeline.example.yaml`、两个 skill，并修改 `AGENTS.md`）。
3. 先跑一次测试，记录**失败的原样输出**（此时 `tools/pipeline.py` 还不存在，失败是预期的）：
   `python -m unittest tests.test_pipeline -v`
4. 新建 `tools/pipeline.py`，按下面的"接口规格"实现。只依赖 Python 标准库和 PyYAML（没有就 `pip install pyyaml`）。
5. 再跑测试，直到全部通过（见轮数上限）。
6. 在示例文件上跑三个命令，把输出存下来：
   ```
   python tools/pipeline.py validate docs/pipeline.example.yaml
   python tools/pipeline.py render docs/pipeline.example.yaml > docs/auto/CARD-001/pipeline.mmd
   python tools/pipeline.py impact docs/pipeline.example.yaml D2
   ```
7. 按 `templates/EVIDENCE_PACKET.md` 写证据包 `docs/auto/CARD-001/PACKET.md`。
8. `git add` 本卡产生的文件并提交到 `card-001` 分支（提交信息："CARD-001：pipeline 工具"）。**不要 push。**

## 接口规格
YAML 顶层是 `nodes:`，每个节点：`id`（全局唯一）、`name`、`status`（只能是 todo / doing / done / blocked）、可选 `after`（依赖的节点 id 列表）、可选 `children`（同样结构的子节点列表）。

| 函数 | 行为 |
|---|---|
| `load(path) -> dict` | 读 YAML，返回解析后的字典 |
| `flatten(p) -> list[dict]` | 深度优先列出所有节点（父在前、子紧随其后），每个节点多一个键 `parent`（父节点 id；顶层为 `None`） |
| `validate(p) -> list[str]` | 返回错误信息列表，没错为空列表。要查：id 重复（信息含"重复"和该 id）；status 不合法（信息含"status"和那个非法值）；after 指向不存在的 id（信息含那个 id）；after 依赖有环（信息含"环"） |
| `downstream(p, node_id) -> list[str]` | 该节点变动后受影响的节点，排好序，不含自己。规则：B 的 after 里有 A，则 B 受 A 影响；子节点变动时，它的父节点受影响；影响可传递。节点不存在时抛 `KeyError` |
| `to_mermaid(p) -> str` | 第一行 `flowchart LR`；有 children 的节点画成 `subgraph <id>["<name>"]` … `end`，其余画成 `<id>["<name>"]`；每条依赖画成 `<after 里的 id> --> <id>`；为 todo / doing / done / blocked 各定义一个 `classDef`，并给每个节点一行 `class <id> <status>` |

命令行：`python tools/pipeline.py validate|render|impact <yaml> [节点 id]`。validate 打印错误、有错时退出码 1；render 打印 mermaid；impact 每行打印一个 id。

## 验收标准（动手前写定）
- `python -m unittest tests.test_pipeline -v`：7 项全部通过。**不得修改 `tests/` 下任何文件。**
- 第 6 步 impact D2 的输出应为：`D`、`D3`、`E`、`P`、`T`（每行一个）。
- 只新增 `tools/pipeline.py` 与 `docs/auto/CARD-001/` 下的文件；除第 2 步解压的内容外，不改其他文件。

## 轮数上限与停止条件
- 测试不过时最多修 **2 轮**。每轮在证据包第 5 节记一行：失败现象（原文）、改了什么、结果。
- 遇到以下任何一种，**立刻停止**并写证据包：2 轮用完仍有失败；觉得需要改测试；需要改卡片范围外的文件；规格有歧义需要做决定。

## 产出
- `tools/pipeline.py`
- `docs/auto/CARD-001/PACKET.md`、`docs/auto/CARD-001/pipeline.mmd`
