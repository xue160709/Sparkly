---
name: update-prd
description: "需要建立或维护跨 change 的产品全貌时使用：「更新 PRD」「同步一下文档」「PRD 该更新了」「建个 PRD」，以及 change 归档时的 as-built 同步。单写 prd/**（README、architecture 与模块四件套），如实描述现状。"
---

# Update PRD · 产品全貌的唯一维护者

PRD 反映整体不同功能的描述与架构，方便开发时理解。它是 `changes/` 的物化视图，不是事实源——冲突时 `changes/` 赢、`prd/` 重建；删掉整个 `prd/` 重跑一次同步，结果应当等价。

**一句话判据**：这句话回答「这次改了什么、谁确认的、做完没有」→ `product-spec`；回答「现在整体是什么样」→ 本 Skill。两个都沾的，是一次 change 完成后的产品事实：先由 `product-spec` 落进 change，归档时由本 Skill 投影进 `prd/`。

## 写入边界

本 Skill 是 `prd/**` 的唯一写入者（README、architecture 与模块四件套）。不写 `changes/` 任何文件——change 状态机、归档、`INDEX.md` 与 `deferred/` 恒由 `product-spec` 单写（⟵ 边界2）。正文只做后向投影，不出现前向写入动词：不新增计划、不写 Planned、不签发任何产品事实。计划的家是 `changes/active/` 与 `changes/INDEX.md`，欠账在 `changes/deferred/`；`prd/README.md` 只放指向这三处的指针，不复制内容。

## 两个模式，方向恒后向

| 模式 | 触发 | 投影源 |
| --- | --- | --- |
| `BOOTSTRAP` | 仓库没有 `prd/`、也没有已离开 `active/` 的 change，只有既有代码，首次需要产品全貌基线时 | 既有代码（唯一无上游 change 的模式） |
| `AS_BUILT_SYNC` | change **离开 `active/`**（归档，落点 `deferred/` 或 `archive/`）时执行一次 | 该已落盘的归档 change |

- `BOOTSTRAP` 是对既有代码的一次性反推，投影源是代码而非 change，因此仍不是原生事实源；它不需要先有 change，也不触发 `INIT_EXPLORING`。冷启动同时带着新需求时是两件事：先 `BOOTSTRAP` 建现状基线，新需求走 change。用户确认只用于划边界，不用于写未实现的计划。
- `AS_BUILT_SYNC` 语义为**归档即同步**：change 离开 `active/` 时把其产品事实如实同步进 `prd/`，正文不挂证据标注；核销时不重复同步。内部按同步意图分路：单模块增量 / 多模块迁移 / 全量重建，按 diff 影响面选最小者。`prd/` 尚不存在时（从零起步的首个 change 归档）固定走全量重建，投影源是该 change 与当前代码，`prd/` 由此建立，不走 `BOOTSTRAP`。
- 从零想法生成第一版范围不归本 Skill：那是 `product-mvp` 写进首个 change 的草稿，本 Skill 只在它归档后投影。
- 产品功能、对象、流程或接口的变化默认来自已落盘的归档 change；`BOOTSTRAP` 例外（源是代码）。

## 状态如实转述

状态判定读 `product-spec` 的落盘结果（change frontmatter 的 `status` / `verify_debt`），不自行认定。PRD 如实描述现状、不挂证据标注；验证状态另有家——欠账看 `changes/deferred/`，成色看 change 自己的 `status`。`verified` 的判定标准归 `product-spec`，本 Skill 读它、不改它。as-built 被后续核销证伪时不回头修正，PRD 允许陈旧，靠 change `status` 提示。代码事实优先：git diff 是线索不是事实，写入前以当前代码为准。发现「原始目标未实现」的差距时报告给主 Thread，由 `product-spec` 或 `project-work` 按各自单写节转交落入适用 active change 的 `TODO.md`（⟵ 边界2），不在 `prd/` 里造任务清单。

## PRD 目录结构

```text
prd/
├── README.md                 概览 + 模块索引 + 关键决策 + 在途计划指针（指向 changes/active、deferred、INDEX.md）
├── architecture.md           模块关系、核心产品对象、全局用户旅程
├── .product-spec-sync.json   全局机器同步状态
└── <module>/
    ├── README.md             产品状态与用户流程
    ├── design.md             对象/规则/旅程/状态（只写现状 as-built，不写计划）
    ├── technical.md          代码入口/schema/调试
    └── sync.json             模块机器同步状态
```

不设验收模块与 `decisions.md`——GWT 唯一事实源恒为 `changes/<id>/ExampleMapping.md`（恒归 `product-spec` 单写）；关键决策写模块 README。模块四件套不挂在途 change 指针：「这个模块正在被改吗」去 `changes/active/` 查。根目录 `USER_PROFILE.md` 仍是画像唯一事实源，PRD 只放指针。模块划分见 `references/MODULE-DISCOVERY.md`（产品即流程时按职责域划）。

## 工作流

1. 判定模式：change 离开 `active/` → `AS_BUILT_SYNC`（`prd/` 不存在时走全量重建）；`prd/` 不存在、没有已离开 `active/` 的 change、只有既有代码且需要全貌 → `BOOTSTRAP`。
2. 读投影源：`BOOTSTRAP` 读代码结构与 `USER_PROFILE.md`；`AS_BUILT_SYNC` 读该归档 change 的 `product.md` / `design.md` / `TODO.md` 证据与相关代码。
3. 按 `references/MODULE-DISCOVERY.md` 定位受影响模块；模块数 ≥3 且相互独立时可按 `references/PARALLEL-ORCHESTRATION.md` 并行编排（共享单点文件恒串行）。
4. 写入模块四件套与根级文件，遵循 `references/PRD-CONVENTIONS.md` 与 `PRD-TEMPLATES.md`；只写 Current，不留 Planned 段位。
5. 更新 `sync.json` / `.product-spec-sync.json`，报告写入文件与未确认点。

## 完成标准

- 每项写入 `prd/` 的事实都能追溯到归档 change 或（`BOOTSTRAP`）现有代码；没有前向计划被写进 `prd/`。
- 模块索引、相对链接与 `sync.json` 一致；`scripts` 无新增破链（`../product-spec/scripts/check_links.py`）。
- 报告：更新的模块、同步来源（change-id 或 commit）、未确认点。

## 渐进披露

- PRD 规范与模板：`references/PRD-CONVENTIONS.md`、`PRD-TEMPLATES.md`
- 模块发现与同步状态：`references/MODULE-DISCOVERY.md`、`PRD-SYNC-STATE.md`
- 并行编排：`references/PARALLEL-ORCHESTRATION.md`（worker：`.agents/agents/prd-module-writer.toml`，模型档位按 `AGENTS.md` 选取）
- 引用检查：`../product-spec/scripts/check_links.py [repo-root]`

## 停止条件

默认自判推进；只在触及硬边界时 STOP（⟵ 边界7）：要求本 Skill 写 `changes/**` 或签发前向计划（⟵ 边界2、边界4）、投影源与代码事实冲突且无法归因、或缺少执行权限。`BOOTSTRAP` 划边界的取舍未定时返回缺口请用户确认，不自行扩大范围（⟵ 边界1）。
