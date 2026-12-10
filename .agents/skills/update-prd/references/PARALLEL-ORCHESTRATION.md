# 并行编排（map-reduce）

当一轮 `update-prd` 要同时建立或同步 ≥3 个模块时，用 **「中央发现与共享语义 → 每模块 writer 并行 → 串行合并共享单点」**。产品对象、导航和共享契约由编排者中央化，避免 worker 为同一概念写出不同定义。核心原则与单写者矩阵同源：**共享单点文件恒串行写，模块目录并行写**。

worker 的职责、输入与隔离约束见 `.agents/agents/prd-module-writer.toml`（模型档位按 `AGENTS.md` 显式设置）；本文件只描述编排者侧协议。`prd/` 未建立或模块数 < 3 时不并行，直接由主会话串行完成。

## 何时并行 / 何时不并行

**适合并行**：`BOOTSTRAP` 一次建 ≥3 个模块；全量重建或多模块迁移同步。

**不并行（串行更稳）**：受影响模块 ≤2；增量同步只动一两个模块；模块边界尚不清晰、需要边读边判断归属——先把发现做扎实再决定是否 fan-out。

## 编排者三阶段

### 阶段 1：map（中央做一次，不下放）

1. 沿用 `SKILL.md` 步骤 1–3 已读入的 `USER_PROFILE.md`（若存在）、`prd/README.md`、`prd/.product-spec-sync.json` 与投影源（归档 change 或代码结构），不重读。
2. 定基线：`git rev-parse HEAD`；有同步状态走 `git diff <lastPrdSyncCommit>...HEAD`，否则全量扫描（见 `PRD-SYNC-STATE.md`）。
3. 模块发现沿用 `SKILL.md` 步骤 3 按 `MODULE-DISCOVERY.md` 得到的那一次结果（产品即流程时按职责域划），不跑第二遍。
4. 统一跨模块产品对象、导航、视图归属与后端/IPC/数据共享契约——由编排者单写，不让 worker 自行裁决。

### 阶段 2：fan-out（并行 spawn，每模块一个 writer）

在一条消息里并行发起多个 `prd-module-writer`。每个 prompt 自包含，至少含：

- 模块 slug、`prd/<module>/` 目录、该模块的代码范围清单（阶段 1 结果）。
- 投影源摘要：归档 change 的产品事实片段，或 `BOOTSTRAP` 的代码证据范围。
- 与该模块相关的用户画像摘要（无则写「无」）。
- 同步模式（bootstrap / incremental / full-resync）、diff 范围或「全量」、当前 `HEAD` sha 与日期。
- 该模块涉及的共享契约定义（如有）。
- 必读规范：`PRD-CONVENTIONS.md`、`PRD-TEMPLATES.md`、product-design 的 `module-design-template.md`。

并发安全由隔离保证：每个 worker 只写自己的 `prd/<module>/` 四件套，不写任何共享单点文件，结果以结构化摘要返回。

### 阶段 3：reduce（编排者串行合并，单写者）

收齐 worker 摘要后，由编排者串行写共享单点文件：

- `prd/README.md`：合并模块索引行、更新项目概览与在途计划指针段。
- `prd/architecture.md`：按 worker 返回的对象与关系摘要统一改写，语义冲突时编排者裁决后重派相关模块。
- `prd/.product-spec-sync.json`：写本轮 `lastPrdSyncCommit`(=HEAD)、`workflow`、`modulesUpdated`、`notes`。
- TODO 差距：与既有 change 目标的客观差距报告给主 Thread，由 `product-spec` 或 `project-work` 按单写节转交落入适用 change 的 `TODO.md`（⟵ 边界2），或回报用户；新的设计建议路由 `product-discovery`，不落 `prd/`。
- 无法归类的写「待确认」或回报用户。

## 串行 / 并行边界速查

| 资源 | 谁写 | 并行安全 |
| --- | --- | --- |
| `prd/<module>/README.md`、`design.md`、`technical.md`、`sync.json` | 各 writer（每模块独占） | ✅ 物理隔离 |
| `prd/README.md`、`prd/architecture.md` | 编排者 reduce | ❌ 单点，串行 |
| `prd/.product-spec-sync.json` | 编排者 reduce | ❌ 单点，串行 |
| `USER_PROFILE.md` / `GUARDRAILS.md` | 都不写；变化回到 `product-discovery` | — |
| `changes/**` | 都不写（恒归 `product-spec`） | — |
| 业务代码 | 都不写（只读） | — |

## 失败与降级

- 某 worker 失败或范围越界：只重派该模块，不影响其他模块结果。
- worker 报「共享契约缺定义」：编排者补全定义后重派相关模块。
- worker 报「路径不存在 / 无法归类」：进「待确认」，不强行写进 README。
- 无 subagent 工具时串行降级，逐模块完成。
- 全程遵守：代码事实优先、只写 as-built、引用路径先核对存在。
