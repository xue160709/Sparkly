# Interface 设计

当用户想为已选 deepening 候选探索替代 interface 时，使用本并行 sub-agent 模式。基于「Design It Twice」（Ousterhout）—— 第一个想法未必最好。

使用 [LANGUAGE.md](LANGUAGE.md) 词汇 —— **module**、**interface**、**seam**、**adapter**、**leverage**。

## 流程

### 1. 框定问题空间

在启动 sub-agent 之前，为所选候选写面向用户的问题空间说明：

- 任何新 interface 需满足的约束
- 将依赖什么，以及属于哪一类（见 [DEEPENING.md](DEEPENING.md)）
- 粗略示例代码 sketch，用于把约束具体化 —— 不是提案，只是让约束可感知

展示给用户，然后立即进入步骤 2。用户阅读思考时，sub-agent 并行工作。

### 2. 启动 sub-agent

用当前环境可用的 sub-agent 工具并行启动 3 个以上 worker。若没有 sub-agent 工具，主会话按下面 3 个设计约束串行模拟三轮独立方案，并明确标注「未并行」。每个方案必须为 deepened module 产出 **截然不同** 的 interface。

每个 sub-agent 用独立技术 brief 提示（文件路径、耦合细节、[DEEPENING.md](DEEPENING.md) 依赖类别、seam 之后是什么）。brief 独立于步骤 1 面向用户的问题空间说明。给每个 agent 不同设计约束：

- Agent 1：「最小化 interface —— 入口点最多 1–3 个。每个入口点的 leverage 最大化。」
- Agent 2：「最大化灵活性 —— 支持多种用例与扩展。」
- Agent 3：「优化最常见调用方 —— 让默认路径尽可能简单。」
- Agent 4（如适用）：「围绕 ports & adapters 设计跨 seam 依赖。」

brief 中同时包含 [LANGUAGE.md](LANGUAGE.md) 与项目领域词汇（如 `prd/architecture.md` 或 `CONTEXT.md`），使各 sub-agent 在架构语言与项目领域语言上命名一致。

每个 sub-agent 输出：

1. Interface（types、methods、params —— 以及 invariants、ordering、error modes）
2. Usage example，展示调用方如何使用
3. Implementation 在 seam 之后隐藏什么
4. 依赖策略与 adapters（见 [DEEPENING.md](DEEPENING.md)）
5. Trade-offs —— leverage 高之处与薄之处

### 3. 呈现与对比

顺序呈现各设计以便用户吸收，再用文字对比。按 **depth**（interface 处的 leverage）、**locality**（变更集中处）、**seam 位置** 对比。

对比后给出你的推荐：哪个设计最强及原因。若不同设计的元素可组合，提议混合方案。要有主见 —— 用户需要明确判断，不是菜单式罗列。
