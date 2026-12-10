---
name: product-spec
description: "需要把已确认产品结论落盘或推进 change 生命周期时使用：「生成 spec」「生成工单」「建个 change」「这个定了」，以及设定验收档位与归档。单写 changes/** 容器、状态机、Acceptance 与 deferred/ 台账。"
---

# Product Spec 与 Change 生命周期

本 Skill 单写 `changes/**`：change 容器、frontmatter 状态机、change 内 Acceptance 与完成定义、`TODO.md` 初始项、归档与 `deferred/` 台账（⟵ 边界2）。显式 `change` 入口只是本 Skill 的兼容路由，不持有第二份合同。它不拆代码 writer、不限制实现文件，也不编排路径所有权；实现与验证分别交给 `project-work` 和 `project-verify`。

**一句话判据**：这句话回答「这次改了什么、谁确认的、做完没有」→ 本 Skill；回答「现在整体是什么样」→ `update-prd`（`prd/**` 的唯一写入者，见 `../update-prd/SKILL.md`）。两个都沾的，是一次 change 完成后的产品事实：先由本 Skill 落进 change，归档时由 `update-prd` 投影进 `prd/`。

探索草案恒为候选。产品边界、规则、信息架构、主流程、权限或用户可见行为的新增与改变，来自用户确认或正式来源；宽泛的“实现/完成”不等于确认尚未展示的产品选择（⟵ 边界1、边界4）。

## Change 结构与类型

需要跨文件、跨会话、明确设计交接或可追溯验收时，使用：

```text
changes/
├── INDEX.md
├── active/<change-id>/            在做
│   ├── exploration.md   多写 · 按 skill 分节（契约见 product-discovery/references/exploration-contract.md）
│   ├── product.md       探索期多写 · aligned 后本 Skill 单写 · frontmatter 恒单写
│   ├── design.md        探索期多写 · aligned 后 product-design 单写
│   ├── TODO.md          「初始项」本 Skill 单写 · 「新发现」与进度回写归 project-work
│   ├── userStory.md     可选（按需生成）· aligned 前多写草稿 · aligned 后本 Skill 单写
│   ├── ExampleMapping.md 可选（按需生成）· 同上 · GWT 唯一事实源
│   ├── PainPoints.md    可选 · user-perspective-review 单写 · 评审后按需创建，不入 INIT 建包与 aligned 签名
│   └── view.html        change-report 单写 · 脚本只校验
├── deferred/<change-id>/          做完了，验收欠着（扁平，无年份层；目录即台账）
└── archive/<year>/<change-id>/    终态，只读（⟵ 边界6）
```

`change-id` 使用 `chg-YYYYMMDD-<slug>`，冲突时追加序号。历史 archive 保持原格式可读，不为迁移形式改写。

- `product`：改变用户行为、产品规则、体验、共享语义或 Acceptance。
- `technical`：重构、依赖、性能、基础设施或内部修复；保持产品行为不变，引用现有 Acceptance 或明确不回归结果，不伪造产品 Delta。

`product.md` frontmatter 至少记录 `change_id`、正整数 `revision`、`change_type`、`status`、`confirmation_source` 与 `aligned_at`。状态为 `exploring | draft | ready | implementing | delivered | verified | blocked`；归档时写真实 outcome，并更新 `INDEX.md`。

- `delivered`：实现完成、`project-work` 自检证据已落 `TODO.md`、正式验收欠账。它是终态之一，不是过渡态——可以直接归档，也可以后续被核销升到 `verified`。
- `verified`：精确版本上适用 P0/P1 全部有 PASS 证据（标准不降）。

只有确认范围、产品语义或完成定义改变才升 revision；文件、helper、重构路线与 TODO 调整不升，`exploring` 期草稿迭代也不升。change 状态字段只存在于 `product.md` frontmatter，其余文件不重复。

**去重铁律**（每类内容唯一落点，另一处只引用不复制）：

| 内容 | 唯一落点 | 另一份怎么办 |
| --- | --- | --- |
| 流程图 / 状态机图 | `design.md` | `product.md` 引用，不复制 |
| 影响面 / 落点总览（文件级） | `design.md` | `product.md` 不列文件表 |
| 取舍与待决（`Q-`） | `product.md` | `design.md` 只写已定方案，不重述取舍 |
| 风险 | 产品/体验 → `product.md`；实现/结构 → `design.md` | 不交叉复制；边界不清时归 `product.md` |
| 业务规则正文 | `ExampleMapping.md` 蓝卡（存在时） | `design.md` 规则章节只写 `R-<us>.<n>` 编号引用 |
| `DI-*` | `design.md` | — |
| 完成定义 | `product.md` | — |

`aligned_at` 约束**定稿**，不约束动笔：为空时 `exploration.md` / `product.md` 正文 / `design.md`（及两份四色卡产物草稿）是多写草稿（参与对齐的决策类 skill 都能补充，改他人已确认内容须标注 ⟵ 边界2）；用户在 `view.html` 或对话中明确确认后本 Skill 写入 `aligned_at`，草稿 ID 固化为合同，文件收回严格单写。`aligned_at` 写入后 `exploration.md` 再变更则签名失效：清空 `aligned_at`、退回 `exploring`，下游已签发产物作废。例外：§5（用户证据）与 §7（交互风险）是证据附录，只追加新证据、不改动已对齐的方案与范围时不触发签名失效；追加的证据若推翻已对齐结论，仍走签名失效流程。签字后修订 `userStory.md` / `ExampleMapping.md` 的规则见「需求原子化」节。

首次建立 change（`INIT_EXPLORING`）一次建齐五件：`exploration.md` 骨架（按章节契约）、`product.md` / `design.md` / `TODO.md` 草稿位，并调用 `change-report` 生成 `view.html` 初版；`userStory.md` / `ExampleMapping.md` 按需生成，不预建空文件。**建档这一轮就问 `verify_policy`**（主问点，见下节）；由 `product-mvp` 建档时，这一问并入它的确认点 1。

## 验收档位 `verify_policy`

frontmatter 三个字段：

| 字段 | 何时写 | 取值 |
| --- | --- | --- |
| `verify_policy` | 建档轮主问；未定的在开发指令时兜底补问一次 | `none \| blocking \| deferred`；未定时按 `none` 执行但提示一句 |
| `verify_debt` | 归档时 | `AC-*` 列表 或 `none` |
| `impl_commit` | 进入 `delivered` 时 | commit sha，或 base commit + 可复核 diff 标识 |

**字段缺失或留空 = 未问过；显式写 `none` = 已定**，两态可辨。不自动翻档、不提示危险类别；全程有效提问最多一次，`delivered` 之后不再主动问。

三档按**归档与验收的时序**定义——回答的是 change 怎么归档，GWT 写作时机是推论：

| 档 | 验收 | 归档时机 | 归档时 `status` | 正式 GWT |
| --- | --- | --- | --- | --- |
| `none`（默认） | 不验收 | 做完即归档 | `delivered` | 不写 |
| `blocking` | 做完立刻验 | 验收通过后才归档 | `verified` | 开工前写，驱动 ATDD，收工自动跑 |
| `deferred` | 延后/批量 | 做完即归档，整个 change 目录落 `deferred/` | `delivered` + `verify_debt` | 开工前写（推荐）或事后依冻结 Spec 补写 |

## 模式与写入矩阵

| 模式 | 写 Planned | 写 Acceptance | 确认来源 |
| --- | --- | --- | --- |
| `INIT_EXPLORING` | 否 | 否 | 不要求（不写产品事实） |
| `PLAN_DELTA` | 是 | 按 `verify_policy` | 用户确认 |

- `INIT_EXPLORING`：在探索起点建立 change 容器（`status: exploring`）。写入全为否，因此无需确认来源；由 `product-discovery` 在决策熵 M/L、进入 `intent-decision`、或用户显式要求建 change 时触发；从零起步时由 `product-mvp` 在六问与成形评审之后、写第一版产品说明前触发。
- `PLAN_DELTA`：只落盘已确认变化，不把当前代码或候选方案提前写成现状（⟵ 边界4）。
- PRD 的建立（`BOOTSTRAP`）与 as-built 同步（`AS_BUILT_SYNC`）归 `update-prd`（`../update-prd/SKILL.md`），本 Skill 不承载。

## 自动闭环与写入

用户已授权正式写入且不存在改变产品结果的未决取舍时，把创建/选择 change、写 Product 与 Acceptance、检查引用视为一次连续事务。决策熵 S（单点文案、可逆小交互）不创建 change；M/L、互斥终局、或用户显式要求建 change 时由 `product-discovery` 触发 `INIT_EXPLORING`；从零起步由 `product-mvp` 触发。稳定 ID、模板、章节和可从确认语义推出的 Acceptance 属于确定性执行细节，不逐项追问。

已有匹配 active change 时复用；多个候选同时匹配时请用户选择。没有适用 change 时创建一个，不以建包扩大业务代码、发布、部署或仓库外动作权限（⟵ 边界3）。本 Skill 是 change 容器与状态机的唯一写入者（建目录、`product.md` frontmatter、`status` / `revision` / `aligned_at`、归档、`INDEX.md`、`deferred/` 整目录移动），任何阶段不移交（⟵ 边界2）；探索期 `product.md` 正文接受其它决策类 skill 补充，`aligned_at` 写入后收回单写。不替 `product-design` 决定设计。

### 开发指令快速通道

用户下达明确开发指令 = `explicit_user_statement`（对话与 `view.html` 确认等效）。**同会话说「开发吧」即视为方案已展示，不做认定、零打断**；**跨会话**退回问一次「是按 view.html 里的方案开吗？」。触发一次连续事务，分支全图见 `references/dev-instruction-fastpath.md`。四条硬约束：

- **完成定义永远在这一轮写**，不受 `verify_policy` 影响——快速通道不能绕过它。
- **正式 P0 Acceptance 是否当场写，服从 `verify_policy`**，不是快速通道的默认动作。
- **打断至多一次**：跨会话确认与档位兜底反问若同时出现合并为同一轮，不对同一件事重复发问。落盘后逐项回报，用户就地纠正。
- **档位问的是归档时序，不是 GWT 时机**：反问文案让「做完直接归档 / 验完再归档 / 先归档以后再验」三条路可辨。用户忽略即 `none`；只说「要验收」而未指定时序时默认 `blocking`（验完再归档）——唯一不产生欠账的验收路径，选错代价最小。

## 需求原子化：userStory、ExampleMapping 与 TODO 生成

### 两份产物按需生成

需求存在理解可能不一致的地方（多角色、规则密集、边界不清）或用户要求时，生成 `userStory.md`（黄卡：As a / I want / So that）与 `ExampleMapping.md`（蓝卡规则 `R-<us>.<n>` + 绿卡例子挂其下）；用户可在任意时点要求生成。红卡（未决）不进这两份文件，以一行引用回流 `product.md` 的 `Q-xxx`。未生成两份产物的 change：aligned 前置只剩完成定义 + 未决问题清零，红卡硬闸与 `check_example_map.py` 仅在 `ExampleMapping.md` 存在时适用。

链路与时序、写作口径与 ①② 的 subagent 调用见 `references/requirement-atomization.md`；本节只留闸门与恒定动作。

### 红卡硬闸与 ASSUMED 出口

`ExampleMapping.md` 存在未回流红卡时不得写 `aligned_at`（⟵ 边界1）。判据：`Q-xxx` 行在 `product.md`「未决问题」表 = 未答，行在「已确认决策」表 = 已答，一个编号只在一处；修订用新编号，不划线。机检：`scripts/check_example_map.py`。

红卡清零有两条出口：

- **答掉**：用户裁决。
- **降级为假设**：不触及边界①③⑥（三条的定义见 `.agents/docs/boundaries.md`，不在此转述）的红卡，可写下默认答案，以 `Q-xxx [ASSUMED]` 行移入「已确认决策」表；用户随时可推翻，推翻走 `revision` +1 不清签名，除非推翻产生新的边界级红卡。**边界①③⑥的红卡不得 ASSUMED，必须问；拿不准时按边界处理**（⟵ 边界7）。

### 签字后修订

签字后修订两份产物：只有新增红卡才清空 `aligned_at` 退回 `exploring`；其他修订保留签名、`revision` +1、`TODO.md` 打补丁不重生成。

### TODO 生成（⑤）

`TODO.md` 分两节，节即来源：「初始项」只有本 Skill 写（含范围修正），「新发现」只有 `project-work` 写；归档时本 Skill 可合并新发现节。生成前**先读 `prd/`** 拿现状基线，避免把已有能力拆成新任务；`prd/` 不存在时降级读 change 与代码事实并标注「无 PRD 基线」。有 `ExampleMapping.md` 时场景型任务 1 绿卡 ↔ 1 任务、`covers` 引用其编号；无绿卡可 covers 的支撑型任务写动作型 + 断言/计数判据；均不用 GWT 句式。`design.md` 有「首版实施顺序」（`product-mvp` 产出）时，初始项按该顺序排列：脚手架 → 共享地基 → 各模块 → 收尾，每项写可观察结果。

## Spec、Acceptance 与 ATDD

Decision 回答目标、非目标与方向；Behavior 写对象、规则、状态、不变量、失败与恢复；Experience 写信息架构、主旅程与页面职责。Implementation 细节归 `project-work`，不是产品合同。

**Acceptance 分层**：

| 层 | 内容 | 位置 | 何时写 |
| --- | --- | --- | --- |
| 完成定义 | 1–3 句，无稳定 ID，无 GWT 格式 | `product.md` | **永远写**，随 `aligned_at` 一起落 |
| 正式 GWT | 稳定 ID + Given/When/Then + 四类场景覆盖 | `ExampleMapping.md`（就地升格，不另建文件） | `none` 不写；`blocking` 开工前写；`deferred` 开工前写、事后执行 |

**成熟度用编号表达，不用文件表达**：`ExampleMapping.md` 内例子有切分态（粗略、够人看懂、不带编号——默认形态是 friends 命名法 `The one where …`；结构化数据用表格、需要具体化用具名人物叙事、空间/时间约束用草图）与可执行态（GWT + 稳定 `AC-<DOMAIN>-NNN`，DOMAIN 从 change_id 派生）。Gherkin 化是选了验收档后的显式升格动作，不是默认。「本 change 承诺验哪些场景」= 同文件内带 `AC-*` 的例子集合，正反两向可 grep（`none` 档全表不应出现 `AC-*`）。

「P0 在 `ready` 前覆盖成功闭环、最关键失败、状态/数据不变量和一个适用恢复路径」只对 `blocking` 档生效；`deferred` 档后补 GWT 时描述已实现行为的用户可观察契约，不为迁就实现而放松，与实现分开一次动作落盘。

GWT 只写合同，不写代码路径、测试命令或本轮 PASS/FAIL。验证结果写入 change 的 `TODO.md`：Acceptance ID、change revision、精确版本标识、命令/退出码、证据路径与日期；已提交版本使用 commit，未获提交授权时使用 base commit 与可复核 diff（⟵ 边界5）。能自动化的核心场景由 `project-work` 先建立失败测试或失败信号，再实现并转绿；视觉和主观体验使用截图或有边界评审，不伪装成自动化测试（⟵ 边界4）。

## 变化分类

| 发现 | 写入位置 | revision |
| --- | --- | --- |
| 文件、函数、局部技术路线变化且外部行为不变 | `design.md` / `TODO.md` | 不升 |
| 原语义内的边界例子 | `ExampleMapping.md` | 通常不升 |
| 行为、规则、共享语义/schema、权限或完成定义改变 | `product.md`（+ 适用产物） | 升 |
| 原范围外新目标 | 新 Change 或 child change | 升 |

代码与 Spec 冲突时先判断是代码偏离合同、合同偏离用户需要，还是合同不可行；不自动修改任一方来掩盖冲突（⟵ 边界4）。

## 工作流

1. 选择模式（`INIT_EXPLORING` / `PLAN_DELTA`）和 `product | technical` 类型，读取或创建 active change，核对 revision、确认来源和相关产品文件；**先读 `prd/` 拿现状基线**（无则标注「无 PRD 基线」）。PRD 的建立与 as-built 同步归 `update-prd`（`../update-prd/SKILL.md`）。
2. 区分 `explicit_user_statement`、`confirmed_artifact`、`verified_as_built`、`external_evidence`、`agent_proposal` 与 `unknown`。只有前三类中适用的权威来源可写正式事实（⟵ 边界4）。
3. 建档轮问 `verify_policy`（主问点）；未定的在开发指令时按快速通道兜底补问一次。
4. `PLAN_DELTA` 写 Planned 与完成定义；`blocking`/`deferred` 档另写 P0 GWT。保留 Current 语境，不覆盖手写内容。未决问题以 `Q-xxx` 记录，不伪装成 GWT；设计交给 `product-design` 写入 change 的 `design.md`。
5. 需求存在理解分歧风险或用户要求时走四色卡链路（上节）；红卡清零（答掉或 ASSUMED）后写 `aligned_at`，随后生成 `TODO.md` 初始项。`exploration.md` §11 有画像素材且用户已确认时，同一事务按 `references/user-profile-template.md` 写根目录 `USER_PROFILE.md`。
6. 写入前核对将改变的产品事实与来源。已有确认时完成范围内写入；只有新的产品取舍需要确认。Product 与 Acceptance 由当前主 Thread 单写，不委派给 worker。
7. `design.md` 与完成定义（`blocking`/`deferred` 档另加 P0 Acceptance）足以实施后把 change 置为 `ready`；开工置为 `implementing`。验证失败且合同不变时保持 implementing/blocked；语义改变则升 revision，旧验证失效。
8. 收工与归档按下节闸门执行；归档不暗中授权发布或正式验收（⟵ 边界3）。

## 归档与 deferred

**「归档」= 离开 `active/`**，不等于「进 `archive/`」。归档闸门（本 Skill 守）：`TODO.md` 无隐藏未完成 + 自检证据已记录 + `status`/`outcome` 如实。按档分流：

| 档 | 归档前满足 | 落点 | 不满足时 |
| --- | --- | --- | --- |
| `none` | `delivered`（实现完 + 自检证据齐） | `archive/<year>/<id>/` | 退回 `implementing` |
| `blocking` | **`verified`**——本次涉及的 `AC-*` 全部 PASS，否则不得归档（⟵ 边界5） | `archive/<year>/<id>/` | 失败项交 `project-debug`，修复后重验 |
| `deferred` | `delivered` + 整目录已移入 `deferred/`（同一次事务） | `changes/deferred/<id>/` | 退回 `implementing` |

执行归档、移入 `deferred/`、批量核销转正、`INDEX.md` 同步与 `update-prd` 触发时，必须读取并遵守 [references/archive-and-deferred.md](references/archive-and-deferred.md)（`archive/` 恒只读，一切 frontmatter 更新在整目录移入之前完成 ⟵ 边界6）。

## 完成标准

- `PLAN_DELTA`：每项已确认变化都落到唯一 Decision、Behavior 或 Experience 位置并有完成定义覆盖；`blocking`/`deferred` 档的 P0 另覆盖成功闭环、最关键失败、状态/数据不变量和关键恢复路径。
- 去重铁律成立：每类内容只在唯一落点出现，交叉处只有引用。
- `deferred/` 一致性：`verify_debt` 非空 ⇔ change 目录在 `changes/deferred/`；frontmatter 更新恒在整目录移动之前完成，archive 内不再发生写入。
- 所有模式：active change revision、确认来源、status、Product/Design/TODO 与正式文档一致；相对链接有效，不残留可由现有事实确定的占位或缺失 ID。
- 达到以上标准后一次性报告写入文件、确认来源、状态和仍需用户决策的真实未知；没有真实未知时直接报告完成。

## 渐进披露

- 四色卡模板：`references/user-story-template.md`、`example-map-template.md`
- 需求原子化链路与写作口径（生成两份产物时）：`references/requirement-atomization.md`
- 开发指令快速通道流程图：`references/dev-instruction-fastpath.md`
- 归档、`deferred/` 台账与核销细则：`references/archive-and-deferred.md`
- Example Map 检查（红卡硬闸 + 数量提示）：`scripts/check_example_map.py <change-dir>`
- 仓库文档引用检查：`scripts/check_links.py [repo-root]`
- 汇报页事实检查（闸门复检）：`../change-report/scripts/check_view.py <change-dir>`
- 设计系统（首建归 `product-mvp`）：`../product-mvp/references/design-system-prompt.md`、`DESIGN-SYSTEM-TEMPLATE.md`
- PRD 规范与模板：`../update-prd/references/`
- 从零到第一版：`../product-mvp/SKILL.md`；画像模板：`references/user-profile-template.md`

## 停止条件

默认自判推进；只在触及硬边界或用户已确认要求互相冲突时 STOP（⟵ 边界7）：来源冲突、用户尚未选择会改变结果的方向、必须覆盖未知手写内容、现有 change 与目标不一致，或缺少执行权限。两条硬闸：**`aligned_at` 为空时不得签发正式 Acceptance、不得把 `status` 推过 `draft`**（⟵ 边界1）——返回缺口（还差哪个确认），指引用户在 `view.html` 或对话中明确选择；**`ExampleMapping.md` 存在未回流红卡时不得写 `aligned_at`**（⟵ 边界1），清零出口为答掉或 ASSUMED 降级，边界①③⑥红卡不得 ASSUMED。返回缺口、受影响层与最小下一步，不自行签发产品事实（⟵ 边界4）。代码文件范围、模板、稳定 ID 和确定性 Acceptance 补齐不构成 STOP。
