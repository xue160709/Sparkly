---
name: product-discovery
description: "已有产品基线（prd/、change 或代码）下用户提出新想法、功能请求或优先级取舍时使用：「我想加/改 X」「能不能做 X」「A 和 B 先做哪个」「找找参考/灵感」。基于现有事实按决策熵路由探索并收敛为可确认候选。"
---

# Product Discovery：口语想法到可确认产品方案

> 模式：`DECIDE`；可读用户输入、产品资料、代码事实与探索候选。
> 写入：写 active change 的 `exploration.md` 自有节（`§1` 正文 append-only、`§8` 未知、`§9` 收敛，契约见 [references/exploration-contract.md](references/exploration-contract.md)）；探索期可补充 `product.md` / `design.md` 草稿；不碰 `product.md` frontmatter；不写正式 PRD、Acceptance 或业务代码。
> 证据：事实、真实体验、原型实测、结构推演、模拟与未知须分级（词表 `.agents/docs/evidence-levels.md`）并绑定候选版本。
> 确认：分叉选择、范围/规则/Guardrail 与用户可见承诺由用户在 `view.html` 上确认，`aligned_at` 由 `product-spec` 单写。

## 定位

面向已有代码或规格的项目，把口语想法转成可比较、可证伪、可由用户选择的产品候选。它是路由器和收敛者，不是讨论会，也不是产品事实的第二写入者。

## 进入与改道

**进入：**

- “我想加/改一个功能”“A 和 B 先做谁”“这个 pivot 影响什么”；
- “帮我体检这个模块”“用户会怎么看”“把流程和逻辑想清楚”；
- 已有 PRD/代码/TODO，想法尚未成为已确认开发任务；
- Demo 变化影响目标用户、价值、主旅程、对象语义或 API。

**改道：**

- 纯从零（无 `prd/`、无产品 change、无产品代码）的新产品想法 → `product-mvp`，由它收敛第一版范围；已有代码但无 `prd/` 时，`prd/` 的建立归 `update-prd` 首次需要时 BOOTSTRAP；
- 只新增、检查或修正产品边界且不改变现有产品状态 → `product-guardrails`；
- 已进入已确认实现范围且要求开发 → `project-work`；
- 根因未知的异常 → `project-debug`；
- change 事实落盘或状态推进 → `product-spec`；PRD 的 as-built 同步 → `update-prd`。

若既无产品基线也无产品代码，停止本流程并转 `product-mvp`。

## 决策控制面

Product Discovery 是编排与收敛者，不重复实现所有专业方法：

| 缺口 | 调用 | 返回 Discovery 的产物 | 落 `exploration.md` |
| --- | --- | --- | --- |
| 核心意图存在互斥终局、难回退且无法给安全默认值 | `intent-decision` | Intent Spec | `§2` 锁定的维度 |
| 用户如何理解、旅程摩擦或真实反馈证据不足 | `user-perspective-review` | 用户视角评审 | `§5` 用户证据 |
| 用户提出多条问题，但共同根因、页面职责、对象/状态/数据影响不清 | `product-problem-investigation` | 产品问题地图与解决方向 | `§4` 问题与根因 |
| 对象规则、信息架构、交互流程或低保真方案不足 | `product-design` | Product Design Pack | `§6` 方案候选与图 |
| 跨模块冲突、优先级或当前实现影响不清 | `product-impact-analyst` | 影响分析 | 由本 Skill 并入 `§1`/`§8` |
| 确认后仍缺开发级需求 | `requirement-analyst` | `userStory.md` 黄卡草案 | 闸门后，不落探索记录 |
| 缺可执行完成定义 | `qa-acceptance-planner` | `ExampleMapping.md` 例子草案 | 闸门后，不落探索记录 |

按决策熵选择机制：低熵主会话直做；中/高熵默认用 2–3 个只读 Subagent 各出纵向完整方案，在一条消息里并行发起。UI 方案比较需要可运行变体时，每个变体使用独立 throwaway Builder Thread；真实体验探针使用 Explorer Thread。

## 第一步：读取最小现状

**先读 `prd/` 中相关模块的现有内容**：在已有产品事实基础上判断新想法的增量与冲突，不另起一套；`prd/` 不存在时降级为读 active change 与代码事实，并标注「无 PRD 基线」。**判定为「已有」时的出口**：告知已有并给出 `prd/` 位置，本轮不建 change、不写 exploration；用户说「不一样」再转为修改既有能力的 change。

按需读取：

1. `prd/README.md`、相关模块 `README.md`、`design.md`，必要时 `technical.md`；
2. `changes/active/` 与 `changes/deferred/` 中相关的 `product.md`、`design.md`、`TODO.md`；
3. `USER_PROFILE.md`；缺失时不从代码或协作者画像编造；
4. `GUARDRAILS.md` 或等价的已确认边界；未选答案和分析建议不能升级成正式边界；
5. 相关设计系统、Demo Pack、代码入口与最近实现事实。

## 第二步：意图分流门

先尝试写出：目标用户、使用情境、想完成的结果。再判断：

```text
局部不确定 + 有可逆默认值
→ Discovery 内置轻量澄清，最多一次 1–3 个问题

两个以上互斥终局 / 目标冲突 / 难回退
→ 请 product-spec 执行 INIT_EXPLORING（进入 intent-decision 必建 change）
→ intent-decision 滚动探针
→ 产出 Intent Spec，维度锁定结果落 exploration.md §2
→ 返回 Discovery
```

按钮位置、默认时间等实现细节不触发完整 Intent Decision。用户说“你看着办”时给推荐默认值和理由，但进入正式产品状态前仍需确认。

## 第三步：决策熵与编排

| 等级 | 特征 | 默认动作 | 建 change |
| --- | --- | --- | --- |
| S | 单点文案、可逆小交互、无新语义 | 主会话轻量分析 | 否 |
| M | 跨步骤流程、状态变化、单模块对象规则 | 按缺口调用用户视角或产品设计之一 | 是 |
| L | 新核心对象、商业规则、主旅程、重大 UI 或难回退迁移 | 独立纵向方案 + 可选只读 Critic；真实体验用 Explorer Thread | 是 |

命中「是」即请 `product-spec` 执行 `INIT_EXPLORING`，之后每轮产物落 change 而不是留在对话。兜底：**用户显式要求建 change 时即建，不论熵级**——用户意图压过自动判定。

### 用户视角

当用户明确问“用户会怎么想”，或主会话无法判断问题发生在旅程哪一步时，调用 `user-perspective-review`。真实反馈、项目事实、合理推断和模拟心声必须分级；模拟内容不能作为功能有效的证据。

### 产品设计

当想法改变产品对象、归属、生命周期、页面结构、主旅程或用户可见状态时，调用 `product-design`：

- 新功能用 `DESIGN_PROPOSAL`；
- 现有模块优化用 `DESIGN_REVIEW`；
- 本流程不使用 `AS_BUILT_SYNC`（该模式产出 as-built 证据，PRD 投影由 `update-prd` 消费）。

Product Design Pack 至少给出对象关系、规则、信息架构、主旅程、状态、组件交互和确定性图示。高熵时各方案必须纵向完整，不能按产品/UI/技术角色拆成互相依赖的碎片。

### 影响分析

涉及跨模块冲突、优先级/pivot 或架构/API/权限边界时，按需做只读影响分析，并把事实、推断、风险和未知带回主会话。

无 subagent 工具时主会话按对应职责降级分析，并在输出中标注。

### 灵感检索（条件触发）

按 `.agents/docs/inspiration-search.md` 的**三闸**判定——显式闸直接搜；判断闸先征询、默认不搜；开场白、纯优先级排序与纯技术查询恒不搜。判断闸位置在第三步之后是有意的：检索发生在问题已澄清、候选已成形之后；**显式闸不受此位置限制**——用户首轮就点名要搜时当轮搜，与澄清问题并行。

- 落点：`exploration.md` §1 作为判断（附链接）；调用 `product-design` 时随发单传入。
- 检索对象、产物格式、证据等级、执行者与征询纪律见共享文档，不在此复制。

## 第四步：Exploration Brief 与 Eval

发单前冻结目标、候选版本、交付结构、证据规则、完成条件和探针预算。Eval 保留各维度的真实取舍，按 [`references/exploration-eval-dimensions.md`](references/exploration-eval-dimensions.md) 依次做结构与资格门禁、分叉真实性、带证据指针的探针矩阵和停止原因记录。

主会话合并而非堆叠报告：写清意图与证据、核心假设、对象/规则/旅程/恢复、真实分叉、代价与放弃项、最便宜探针、影响与未知。用户需要直接看到各维度的取舍。

## 第五步：确认与交接

交接不是一句话，是四个动作：

1. **产物落盘**：本轮的原话、判断、分叉、未知按章节契约写入 `exploration.md` 自有节；结论可直接补进 `product.md` / `design.md` 草稿（改他人已确认内容须标注）。
2. **回合收口前合并调用 `change-report`** 更新 `view.html`。
   检索到 ≥2 条可视化方向且方案涉及界面时，主动提出「是否让 `/product-design` 按这几个方向出 N 份 mockup（1–3）」，数量由用户定；用户未选则默认 1 份。用户指定份数与真实方向数不一致时（要 5 份超上限 3、要 3 份只有 1 个方向）停下来问一次，列出实际可用方向让用户选。
3. **用户在 `view.html` 上确认**：确认、修改、取消或只保留候选。替换核心用户、放宽/废弃硬边界、改变产品范围或规则时单独点明影响并取得确认。
4. **请 `product-spec` 写 `aligned_at`**：签字后草稿固化为合同，change 侧正式产品事实、Acceptance（落 `ExampleMapping.md`）与画像由 `product-spec` 单写；用户明确确认的不做边界交 `product-guardrails` 写入 `GUARDRAILS.md`；确认后的实现交给 `project-work`。

代码现状只作为证据，Discovery 不把它写进 `prd/`（as-built 投影归 `update-prd` 单写）。前置链的分叉、承重假设、代价与放弃项都已在 `exploration.md`，不随交接蒸发。

## 汇报与边界

汇报候选版本、Eval 结论、用户确认来源、交给 `product-spec` 的输入和下一步路由。

本 Skill 不做：

- 不写业务代码、安装依赖或跑脚手架；
- 不碰 `product.md` frontmatter（状态机归 `product-spec`），`aligned_at` 写入后不再改 `product.md` / `design.md`；
- 不用用户模拟替代真实证据；
- 不把产品设计建议写成 as-built 当前事实。

## 自检

- [ ] 已读取现状事实源，或已正确改道。
- [ ] 高分歧意图已先走 intent-decision，局部细节没有过度追问。
- [ ] 用户证据不足时已调用/降级执行 user-perspective-review。
- [ ] 问题根因与影响面不清时已调用/降级执行 product-problem-investigation。
- [ ] 对象、IA 或交互变化已形成可视 Product Design Pack。
- [ ] 当前事实、模拟、推断、推荐与未知已分开。
- [ ] 用户能从输出复述如何完成主旅程。
- [ ] 方案通过资格门禁，真实分叉、探针结果、依据强度和停止原因已记录。
- [ ] 决策熵 M/L、进入 intent-decision 或用户显式要求时已触发 `INIT_EXPLORING`；本轮产物已落 `exploration.md` 自有节。
- [ ] 写入后已同轮调用 `change-report` 更新 `view.html`。
- [ ] 用户确认后由 `product-spec` 写 `aligned_at` 并单写 change 侧正式产品事实。
- [ ] 已说明下一步 Skill 与本轮未做事项。
