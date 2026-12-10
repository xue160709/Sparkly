---
name: code-review
description: "用户明确要求审查某个给定基点的 diff、分支或 PR 时使用：「review 一下」「看看这次改动有没有问题」「审一下这个 PR」。从固定基点分别做规范与需求兑现双轴审查。"
---

对 `HEAD` 与用户给出的固定起点之间的 diff，做双轴审查：

- **Standards** — 代码是否符合本仓库已文档化的编码规范？
- **Spec** — 代码是否忠实实现了来源 PRD / TODO / 规格？

两轴优先以彼此独立的**并行子代理**运行，避免互相污染上下文，再由本 skill 汇总结果；没有可用子代理工具时按第 4 步串行降级。

规格定位流程见本 skill 目录下的 [`issue-tracker.md`](./issue-tracker.md)。

## 流程

### 1. 锁定固定起点

用户说的固定起点可以是 commit SHA、分支名、tag、`main`、`HEAD~5` 等。若未指定，先向用户确认。

统一记下 diff 命令：`git diff <fixed-point>...HEAD`（三点语法，相对 merge-base 比较）。再用 `git log <fixed-point>..HEAD --oneline` 记下 commit 列表。

继续前先确认起点可解析（`git rev-parse <fixed-point>`）且 diff 非空。坏引用或空 diff 应在此处失败——不要拖进两个并行子代理里才发现。

### 2. 识别规格来源

先阅读本 skill 的 [`issue-tracker.md`](./issue-tracker.md)，再按以下顺序查找来源规格（只读本地文件，不走远程 issue）：

1. 用户作为参数传入的路径。
2. 适用 active/deferred change 的 `changes/{active,deferred}/<change-id>/{product.md,design.md,ExampleMapping.md,TODO.md}`（`none` 档无 `ExampleMapping.md` 时以 `product.md` 完成定义与 `design.md` 的 `DI-*` 为准），以及对应 `prd/<模块>/README.md`；再回退到 `docs/`、`specs/` 下与分支名或功能匹配的文件。
3. 若都找不到，询问用户规格在哪。若用户说没有，**Spec** 子代理跳过，并报告「无可用规格」。

### 3. 识别规范来源

仓库中任何仍然存在且说明「代码应如何编写」的文档，例如 `CODING_STANDARDS.md`、`CONTRIBUTING.md`、`docs/adr/`、相关模块 README 或测试约定。不要把缺失文件或历史脚手架当作规范来源。

在仓库自有文档之上，Standards 轴始终附带下方的 **smell baseline**——一套固定的 Fowler 代码异味（_Refactoring_，第 3 章），即使仓库没有任何文档也适用。约束两条：

- **仓库优先。** 已文档化的仓库规范始终胜出；若仓库明确认可 baseline 会标出的写法，则压制该 smell。
- **始终是判断调用。** 每个 smell 都是带标签的启发（「可能的 Feature Envy」），从不是硬性违规——且与此处其它规范一样，工具链已强制的项直接跳过。

每条 smell 按 *是什么* → *怎么改* 阅读，并对照 diff：

- **Mysterious Name（神秘命名）** — 函数、变量或类型的名字看不出它做什么或装什么。→ 重命名；若想不出诚实名字，说明设计本身含糊。
- **Duplicated Code（重复代码）** — 同一逻辑形态出现在本次改动的多个 hunk 或文件。→ 抽出共享形态，两边都调用它。
- **Feature Envy（依恋情节）** — 方法更多在碰别的对象的数据，而不是自己的。→ 把方法挪到它所依恋的数据所在处。
- **Data Clumps（数据泥团）** — 同样几组字段或参数总是结伴出现（一个类型呼之欲出）。→ 捆成一个类型再传递。
- **Primitive Obsession（基本类型偏执）** — 用原始类型或字符串顶替本该有独立类型的领域概念。→ 给该概念一个小类型。
- **Repeated Switches（重复开关）** — 同一类型上相同的 `switch`/`if` 级联在改动中反复出现。→ 换成多态，或两边共享的一张映射表。
- **Shotgun Surgery（散弹式修改）** — 一次逻辑变更迫使 diff 里多处文件零散修改。→ 把一起变的东西收拢到同一模块。
- **Divergent Change（发散式变化）** — 一个文件或模块因多个无关原因被改。→ 拆分，使每个模块只因一个原因变化。
- **Speculative Generality（夸夸其谈的通用性）** — 为规格里没有的需求加了抽象、参数或钩子。→ 删掉；内联回去，直到真实需求出现。
- **Message Chains（过长的消息链）** — 调用方不该依赖的长链 `a.b().c().d()`。→ 把游走藏进第一个对象的一个方法里。
- **Middle Man（中间人）** — 类或函数几乎只做转发。→ 去掉它，直接调真正目标。
- **Refused Bequest（被拒绝的遗赠）** — 子类或实现者忽略或覆盖了继承来的大部分内容。→ 去掉继承，改用组合。

### 4. 并行启动两个子代理

当前环境支持子代理时，在同一轮并行发起两个彼此独立的只读审查任务（模型与推理档位按 `AGENTS.md`「独立代码审查」行显式设置），不硬编码工具名称或通用代理类型。没有可用子代理工具时，主会话按相同输入分别完成 Standards 与 Spec 两轴，并保持证据和结论分离。

**Standards 子代理 prompt** — 需包含：

- 完整的 diff 命令与 commit 列表。
- 第 3 步找到的规范来源文件列表，**外加完整粘贴第 3 步的 smell baseline**——子代理没有其它途径拿到它。
- 任务说明：「按文件/hunk（相关处）报告——(a) diff 违反已文档化规范的每一处：引用该规范（文件 + 规则）；(b) 发现的任何 baseline smell：命名并引用对应 hunk。区分硬性违规与判断调用——违反已文档化规范可以是硬性的，但 baseline smell 始终是判断调用，且仓库文档化规范优先于 baseline。跳过工具链已强制的项。完整保留全部 P0/P1 硬性违规的 `file:line` 证据，P2 与判断型 smell 精炼合并。」

**Spec 子代理 prompt** — 需包含：

- diff 命令与 commit 列表。
- 规格的路径或已读取内容（含 `issue-tracker.md` 流程定位的本地 change 合同 / PRD / TODO 正文）。
- 任务说明：「报告：(a) 规格要求但缺失或不完整的需求；(b) diff 中规格未要求的行为（范围蔓延 ⟵ 边界1）；(c) 看似已实现但实现偏离契约或 `DI-*` 的需求。每条发现引用规格原文与对应 `file:line`，完整列出全部高影响缺口，次要观察精炼压缩。」

若缺少规格，跳过 Spec 子代理，并在最终报告中注明。

### 5. 汇总与回流

在 `## Standards` 与 `## Spec` 标题下呈现两份报告，可原文或轻微整理。**不要**合并或重排发现——两轴刻意分离（见 _为何两条轴_）。

以一行总结收尾：每轴发现总数，以及各轴内最严重的问题（若有，严重度按 `.agents/docs/severity-levels.md` 的 `P0–P3` 映射）。不要跨轴挑一个「总冠军」——那正是分离所要避免的重排。本 Skill 只输出审查结论，不直接修改代码或规格（⟵ 边界2）：需要修复的实现缺口交 `project-work`，发现合同本身需要调整时交 `product-spec`。

## 为何两条轴

一次改动可以一轴通过、另一轴失败：

- 处处符合规范却实现错了东西 → **Standards 通过，Spec 失败。**
- 完全按 issue 做了却破坏了项目约定 → **Spec 通过，Standards 失败。**

分开汇报，避免一轴掩盖另一轴。
