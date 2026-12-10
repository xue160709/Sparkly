---
name: product-design
description: "方向已定、需要把它变成具体方案或界面时使用：「设计一下」「做个设计出来」「怎么设计」「页面/流程怎么安排」「出个方案/原型/mockup」。基于现有产品事实产出对象模型、业务规则、信息架构、主旅程、页面状态与 1–3 份低保真 mockup。"
---

# 产品设计

> 模式：`DESIGN`（Proposal / Review / As-built）；可读 active change、产品资料、设计与代码证据。
> 写入：写 `exploration.md` §6（方案候选与图）与 change 目录 `mockup.html`；维护 active change 的 `design.md`——探索期它是多写草稿、本 Skill 是整理者，`aligned_at` 后收回单写；改动后在回合收口前合并调用 `change-report` 更新 `view.html`。`prd/**` 的 as-built 投影归 `update-prd` 单写；change 事实、状态与正式 GWT（落 `ExampleMapping.md`）归 `product-spec` 单写。
> 证据：当前事实须有权威文档、代码或验证支持；设计偏好、模拟体验和未验证行为保持候选。
> 确认：对象、规则、IA、主旅程和用户可见行为变化交用户确认后由 `product-spec` 写入 change 事实 ⟵ 边界1、2。

把“产品为什么这样工作”“用户具体怎样操作”和“现有能力如何复用”放在同一份设计中。Design 是整体实现的导航，不是代码文件清单；不得用预设路径限制实现，也不得因现有组件需要调整而另造一套能力。

## 选择模式

| 模式 | 用途 | 是否允许提出新方案 |
| --- | --- | --- |
| `DESIGN_PROPOSAL` | 新功能、新模块或已确认方向的目标方案 | 是，确认前不写正式产品状态 |
| `DESIGN_REVIEW` | 诊断现有产品逻辑、信息架构和交互并给改版方案 | 是，当前事实与建议必须分开 |
| `AS_BUILT_SYNC` | 从代码与已验证行为还原当前设计 | 否，只记录证据支持的当前事实 |

用户没有指定时：含“新建/怎么设计”选 `DESIGN_PROPOSAL`；含“哪里不好/重新设计”选 `DESIGN_REVIEW`；只有规格 as-built 同步链路选 `AS_BUILT_SYNC`。

## 事实源与前置分流

1. **先读 `prd/` 中相关模块的现有内容**（`README.md` / `design.md` / `technical.md`），在其基础上更新，不脱离已有产品事实另起一套；再读 active change 的 `product.md`、相关 Acceptance、现有 `design.md`、TODO、设计系统、Demo 与相关代码。`prd/` 尚不存在时降级为读 active change 与代码事实，并在产出中标注「无 PRD 基线」。
2. 缺画像时不编造目标用户；使用用户本轮明确情境并标为临时假设。
3. 意图存在多个互斥终局、会改变核心对象或主旅程时，先走 `intent-decision`，再带 Intent Spec 返回本 Skill。
4. 用户问题证据不足时，先走 `user-perspective-review`；其输出是问题输入，不是产品事实。
5. 用户只给出一个或一组表面问题，根因、页面职责、对象、状态或数据影响仍不清时，先走 `product-problem-investigation`；其问题地图是设计输入，不是目标方案。
6. `AS_BUILT_SYNC` 只接受代码、已验证行为、已确认设计和稳定文档为证据，不把设计偏好反推成当前事实。
7. 在提出结构前定位当前入口、调用方、数据适配、共享组件和邻近测试；理论上可复用不等于项目事实，要给出代码证据。发现已有能力时优先扩展或适配，只有职责确实不同且共享会增加耦合时才新增平行实现。
8. `DESIGN_PROPOSAL` / `DESIGN_REVIEW` 在形成交互方案前，按 `.agents/docs/inspiration-search.md` 的三闸判定是否由主会话联网检索——本 skill 的检索对象是同类产品的交互模式、信息架构与视觉参考；判断闸在本 skill 的典型形态是界面形态在本地设计系统里没有对应模式，沿用既有模式的改动按恒不搜处理。闸的定义以共享文档为准，不在此改写。结论落 `exploration.md` §6 灵感小节，mockup specbar 标注灵感来源。纯后端、纯数据结构或无界面变化的设计跳过。委派只读 subagent 时检索仍由主会话完成。
9. 被 `product-mvp` 调用（首版）时：用 `DESIGN_PROPOSAL`；输入是 change 的 `product.md`、`design.md` 草稿、根目录 `design-system/DESIGN.md`（如有）与 `exploration.md` §11 画像素材；仓库无 `prd/` 与代码，跳过第 3 步复用图；默认 1 份 mockup，只画第一版核心功能；页面、主旅程与关键状态整理进 `design.md`。技术底座不归本 Skill，由 `product-mvp` 在 mockup 确认后补。

## 工作流

### 1. 定义产品任务

锁定用户、情境、入口、期望结果和成功信号。标记信息为：用户确认、项目事实、合理推断、推荐默认值或未知。

### 2. 建立产品语义

列出实体、模板、实例、容器、视图、事件和外部对象；定义归属、唯一性、生命周期、不变量及删除/重复/完成/归档等规则。用典型案例演算检查逻辑。

### 3. 建立现有能力与复用图

列出当前组件、服务、数据模型、适配层、调用方和测试，说明哪些直接复用、哪些需要扩展、哪些职责确实独立。复用决定必须落到可定位代码；不把“禁止修改旧文件”当成设计理由。

### 4. 设计信息架构

说明入口、导航、页面层级、内容分组、跨模块跳转与对象在不同视图中的身份。避免同一名词同时承担实体、页面和筛选器三种含义。

### 5. 设计旅程与状态

从真实入口写到完成结果；每步包含用户动作、系统反馈、状态变化和退出条件。按需覆盖默认、空、编辑、提交中、成功、错误、取消、撤销、重试、权限、冲突、跨天和恢复。

### 6. 形成交互方案

给出页面/组件职责、操作位置、确认点、乐观反馈、文案/i18n、键盘/焦点、窗口或响应式约束。只有存在真实取舍时才给 2–3 个方案，并明确推荐、代价和放弃项。

### 7. 写 Design Invariants

对实现方式会影响复用、一致性、数据隔离或恢复能力的决定分配稳定 `DI-<DOMAIN>-NNN`。Invariant 写必须保持的结构结果及验证方式，不写文件 allowlist。例如“Project 与 Runtime 共用消息展示语义；上下文差异通过 adapter 表达”。

Product Acceptance 只描述用户可观察行为；内部复用、共享抽象和禁止重复建设写 Design Invariants。TODO 同时用 `covers: AC-...` 与 `preserves: DI-...` 建立映射。

### 8. 画出方案

精确交互必须有确定性图示：

1. Mermaid/ASCII 对象关系、流程或状态图；
2. ASCII、SVG、HTML 或可视化工具生成的低保真线框；
3. ImageGen 只用于视觉气质或空间概念，不能替代准确文案、状态和验收契约。
4. 涉及用户可见界面变化的 `DESIGN_PROPOSAL`/`DESIGN_REVIEW` 默认主动产出 change 目录 mockup，不等用户索要；**每份对应一个真实方案候选或一条灵感方向**；份数、命名、specbar 标注与份数不一致时的反问按 `references/mockup-guide.md`，不在此复制。基线阶梯（现状页面 → `design-system/DESIGN.md` → 相邻页面 → 受约束的自由发挥）、形态选择（交互状态型 / 页面改版型）与七步流程按 `references/mockup-guide.md` 执行，可交互部分须实际渲染验证。纯后端、纯数据结构或无界面变化的设计不产 mockup。

图示规则和文档契约见 `references/product-design-pack.md`；mockup 基线与纪律见 `references/mockup-guide.md`；写模块文档时读取 `references/module-design-template.md`。

### 9. 输出与交接

- `DESIGN_PROPOSAL/REVIEW` 拆双读者：**给人对齐的部分**（方案候选、比较、取舍与图）落 `exploration.md` §6；**给实现导航的部分**（收敛后的整体方案与 `DI-`）落 `design.md`。事实、候选和已确认决定分开；产品语义变化交用户确认后由 `product-spec` 写入 change 事实，正式 GWT 唯一落点是 `ExampleMapping.md`。
- 回合收口前合并调用 `change-report` 更新 `view.html`。
- `AS_BUILT_SYNC`：输出带代码证据的 Current Design Pack 与同步建议；PRD 的 as-built 投影由 `update-prd` 判断并落盘，本 Skill 不写 `prd/**` ⟵ 边界2。
- 实现交给 `project-work`；异步状态机审查交给 `interaction-flow-review`；视觉知识检索交给 `ui-ux-pro-max`。

## Specialist 编排

低熵由主会话完成；中熵可加只读 Subagent。高熵且用户已授权持久 Thread 时，可让少量 Design Thread 各自输出纵向完整方案，不按产品/UI/技术拆专业。候选 Thread 不直接写共享 `design.md`；主会话综合后落盘。需可点击原型时使用隔离的 throwaway Builder，需真实体验时使用 Explorer。

需要不同用户视角时先调用 `user-perspective-review`，再由主会话把分级证据摘要交给产品设计。多模块设计由主会话冻结共享对象、导航与跨模块契约，各模块 Design Pack 只提交候选或代码证据。

## 标准输出

按 `references/product-design-pack.md` 输出，至少包含：

- 设计状态、来源与未知；
- 用户任务与情境；
- 产品对象、关系、规则和案例演算；
- 当前代码入口、能力复用图与新增理由；
- 信息架构；
- 主旅程与状态；
- 页面/组件交互；
- 文案与 i18n；
- 至少一种确定性图示；
- 涉及界面变化时：change 目录 1–3 份 mockup（基线与形态见 `references/mockup-guide.md`）；
- 当前问题、推荐方案与真实替代方案（非 AS_BUILT）；
- 跨模块影响、验收线索和交接决策。
- 稳定 Design Invariants 及验证方式。

## 写入边界

- `AS_BUILT_SYNC` 发现“更好的设计”时只返回候选，不伪装成 Current；交回 `product-discovery` 决策。
- 与 Acceptance（`ExampleMapping.md` 带 `AC-*` 的例子）、已确认 change 范围或 Guardrail 的客观不一致可作为差距返回 `product-spec`。
- 本 Skill 可写 active change `design.md`、`exploration.md` §6 与 change 目录 `mockup.html`。探索期（`aligned_at` 为空）`design.md` 是多写草稿，其它决策类 skill 也能补充，本 Skill 负责整理收敛；`aligned_at` 写入后本 Skill 是 `design.md` 唯一写入者，他方修改请求须经本 Skill。`prd/**` 归 `update-prd` 单写，本 Skill 与 `product-spec` 都不写；change 侧正式事实归 `product-spec` ⟵ 边界2。
- 不修改 `USER_PROFILE.md`、`GUARDRAILS.md`、业务代码或 Acceptance GWT；验证结果写 active change TODO。

## 自检

- [ ] 对象语义、信息架构和交互流程互相一致。
- [ ] 已先定位现有能力与调用方；新增实现有明确职责理由，没有为绕开文件范围而重复建设。
- [ ] 用户可以从输出复述如何从入口完成主任务。
- [ ] 每个提交点、失败和恢复路径都有可见反馈。
- [ ] 当前事实、计划方案、推断和未知没有混写。
- [ ] `AS_BUILT_SYNC` 没有偷偷重设计产品。
- [ ] 图示表达精确结构；生成图片未替代交互契约。
- [ ] 涉及界面变化的方案有 1–3 份 mockup：基线阶梯与形态选择符合 mockup-guide，保留区块未走样，每个差异可追溯编号，交互已实际渲染验证；多份时逐份完成双清单对账。
- [ ] Product Acceptance 与 Design Invariants 分工清楚，TODO 可同时引用两者。
