---
name: project-work
description: "用户下达明确的开发或目标明确的小改指令时使用：「开发吧」「开始做」「实现一下」「按方案做」「快速改一下」。有 active change 时按合同与结果型 TODO 整体实现；无 change 时经 QUICK_PATCH 资格闸直通或建档。"
---

# Project Work

本 Skill 读取 active change 的 `product.md`、`design.md`、`TODO.md`、正式 Spec/Acceptance 和相关代码；可修改授权工作区内为正确实现所需的代码、测试与 `TODO.md` 新发现节。它不写产品事实、Acceptance 正文，也不把候选设计当作确认事实（⟵ 边界2、边界4）。

文件路径不是实现合同。Builder 先发现现有入口、调用方、共享组件、数据适配与邻近测试，并以整体结果为目标；不为了留在预设文件范围内复制已有能力。

## 两个入口

1. **change 实现**（默认）：有适用 active change 时，走开工门 → 实现流程 → 按档收工。
2. **小改直通（`QUICK_PATCH`）**：没有适用 active change 时先过资格闸（见下节）；已有 active change 的范围内修改仍归原 change，不另开直通旁路。

## 小改直通（QUICK_PATCH）

资格按**契约增量**判断，不按 diff 大小、文件数或“听起来小”判断：

| 资格闸 | 可直通 | 进入 change |
| --- | --- | --- |
| 产品语义 | 不新增/改变用户可见能力、产品对象、业务规则、状态/数据语义、失败与恢复路径、完成定义 | 任一项新增或改变；“只加一个按钮”只要承载新能力也在此列 |
| 共享契约 | 不改 API、Schema、持久化、权限、安全边界或跨模块约定 | 任一共享契约变化 |
| 工作形态 | 局部、可逆、单次会话可闭环，不需要跨会话追踪或正式 Acceptance | 需要持续跟踪、多人/跨模块协调、独立设计取舍或正式验收 |
| 事实依据 | 现有 PRD/change/代码已明确目标行为，或只是表现层修正与实现恢复 | 需要先决定“产品应该怎样” |

命中例：错别字/文案润色、间距颜色等局部样式、把 bug 恢复到已有契约、局部重构/日志整理/补现有行为测试。反例：新增一个用户能力、改变错误处理或恢复路径、增加持久化字段、调整权限/API——即使只改一行也进 change。

```mermaid
flowchart TD
    A[用户要求快速修改] --> B{有适用 active change?}
    B -- 有 --> C[进入原 change 的 project-work 流程]
    B -- 无 --> D{无产品/共享契约增量?}
    D -- 是 --> E[读现有事实与代码 → 实现 → 相称自检 → 回报]
    D -- 否 --> F{存在关键互斥取舍?}
    F -- 否 --> G[自动转 product-spec 建 change] --> C
    F -- 是 --> H[只问一次关键取舍] --> G
    E --> I[不写 changes/**；不触发 update-prd]
```

实施中发现原判断不成立时，立即停止 `QUICK_PATCH` 的后续写入并升级：没有新产品取舍就自动建 change，有会显著改变结果的互斥选择才问一次（⟵ 边界1、边界7）。已完成的只读调查和代码事实可带入新 change；不因为已经开始修改就降低建档门槛。直通交付固定回报：改了什么、改动文件、执行的检查、仍存风险；不生成 `product.md` / `design.md` / `TODO.md`，不写 `aligned_at` / `verify_policy`，不触发 PRD 同步。探讨性措辞（「先开发个登录页看看」）本身不构成明确实现指令，先澄清或走探索。

## 开工门

开始实现前确认 active change、revision 与 status，并完成 Ready Gate：

- P0 用户结果、核心规则与不变量明确；
- 主流程、失败、中断与恢复语义明确；
- 跨模块 API/schema/IPC/权限/持久化边界冻结；
- 每项核心行为有完成定义；`verify_policy` 为 `blocking` 或 `deferred` 时另需可观察 P0 Acceptance；
- `design.md` 已说明现有能力复用关系和适用 Design Invariants；
- `TODO.md` 初始项已由 `product-spec` 生成（Builder **消费**结果项，不补位拆解）；场景型条目引用适用绿卡/`AC-*` 与 `DI-*`，支撑型条目带断言判据；
- 剩余未知不改变产品结果或可低成本回滚；
- Builder 的 STOP 条件明确（见文末，收口在硬边界 ⟵ 边界7）。

未通过时先判断缺口性质：**用户已下达开发指令时，自动走 `product-spec` 的开发指令快速通道补齐（签字 + Planned + 完成定义 + 定档），必要时请 `product-design` 补 `design.md`，然后回到本门，不整体弹回用户**；同会话即视为方案已展示、不做认定，跨会话只问一句「是按 view.html 里的方案开吗？」。补齐后仍不满足的，退回适用的产品探索、`product-spec` 或 `product-design`，不边写代码边猜。通过后由 `product-spec` 将 change 置为 `ready`；实际开工置为 `implementing`。

**档位兜底反问**：定档的主问点是 change 首次调用 `product-spec`（建档轮）。进入 `implementing` 前若 `verify_policy` 仍未确定（建档时用户未答或跳过），用一行反问兜底、默认可直接忽略，文案让三条路可辨：「做完直接归档 / 验完再归档 / 先归档以后再验，默认第一种。」已定档则不问。`none` 与缺失的可辨语义、不自动翻档不提示危险类别、全程有效提问最多一次等字段口径以 `product-spec` 的 `verify_policy` 定义为准，不在此复制。

## 执行位置与协作

默认由当前主 Thread 作为一个整体 Builder 完成实现。只读代码调查、方案核对和独立验证可按需委派；不为填满并发槽位预拆多个代码 writer。

只有用户已授权委派、结果天然独立且隔离工作树有明确收益时，才创建写入型 Builder Thread。此时按 outcome、change/revision、Acceptance、Design Invariants、基线、真实硬边界、STOP 与验证发单；不使用文件 allowlist。多个 writer 不在同一工作树同时写入，共享设计或接口变化先回主 Thread 综合。

## 风险触发表

不使用框架准入 manifest。只按本轮真实风险渐进加载：

| 触发 | 读取或检查 |
| --- | --- |
| Electron 主进程/preload/IPC/窗口生命周期 | `references/electron.md`；适用时运行 `scripts/validate_electron_foundation.py` |
| Next.js route/server-client 边界 | `references/nextjs.md` |
| Vite Web Extension manifest/background/content | `references/vite-web-extension.md` |
| API、IPC、第三方请求、storage、复杂转换、重试/降级 | `references/logging-and-debugging.md` |
| Demo 数据、fixtures 或资源 | `references/assets-data-and-fixtures.md` 与 `sync-demo-prototype` |
| 多步骤异步、取消恢复、late event、焦点 | `interaction-flow-review` |
| UI、文案、首用、可访问性或设备适配 | 相关产品画像与设计系统；`ui-ux-pro-max` 仅作知识检索 |

## 实现流程

1. 从 active change `TODO.md` 选择结果项，读取 `product.md`、`design.md`、正式 Acceptance、相关代码、调用方、类型与测试；用 `git status` 保护既有改动（⟵ 边界2）。
2. 建立现有能力与最小失败信号。bugfix 先复现；新行为先查入口、邻近模式、共享组件、adapter 和现有测试。发现设计遗漏的复用点时先更新 `design.md`，不另造平行能力。
3. 将 TODO 的 `covers` 与 `preserves: DI-*` 映射到测试策略。能自动化的核心行为先写失败测试或可复核失败信号；无法自动化时明确证据类型和限制。
4. 实现完整结果。Builder 可以修改授权工作区内所有必要文件；模块内部结构、helper、测试与不改变产品行为的重构由 Builder 决定。行为变化与重构分开说明。
5. 状态/异步覆盖适用的 loading、empty、partial、success、failure、重复提交、取消、超时、重试、恢复和 late event；外部输入在边界校验、规范化并给出可读失败。
6. API/IPC/storage/第三方与降级路径补简短业务意图注释和脱敏运行证据；不记录密钥、token、用户原文或隐私字段（⟵ 边界3）。
7. 新依赖前检查标准库、框架能力和现有 helper；只在明显降低复杂度或风险时添加。删除未使用代码、fixture、mock 与临时日志。
8. 更新 `TODO.md`：进度、部分完成、阻塞与验证证据回写到对应条目；**新发现结果只追加到「新发现」节**（初始项归 `product-spec` 单写，拿不准是范围修正还是新发现时一律写新发现节，⟵ 边界2）。文件或局部技术路线改变不提升 change revision。

## 验证

验证随风险伸缩：V0 文档做 diff/引用检查；V1 跑目标测试、静态检查或 smoke；V2 在稳定集成点增加边界/集成检查；V3 先确认风险，再做实现自检和独立风险检查。正式验收交 `project-verify`，但日常 ATDD 自检由 Builder 完成。

`verify_policy: blocking` 时，能自动化的核心场景先建立失败测试或失败信号再实现并转绿（ATDD）；`none` / `deferred` 走实现 + 自检，自检证据仍按本节记录。

**收工动作按档分流**：

- `none` / `deferred`：实现完成且自检证据齐时，请 `product-spec` 置为 `delivered` 并写 `impl_commit`。
- `blocking`：实现完成后**自动调用 `project-verify` 执行本次涉及的 `AC-*`（增量 Verify），不再询问用户**——档位在开工前已定，收工不重复发问。全部 PASS 后请 `product-spec` 置为 `verified`；有 FAIL 时交 `project-debug`，修复后重验，不以 `delivered` 绕过归档闸门（⟵ 边界5）。

小文案/样式只跑局部 smoke；日常功能、API、状态或 bugfix 跑相关 lint/type/test；数据转换验 fixture；外部依赖验 adapter 与降级；正式 UI/GUI、跨窗口或用户要求的验收交给绑定精确 commit 的 Verifier Thread。浏览器 smoke 不能替代 Acceptance 通过证据（⟵ 边界5）。

每个完成 TODO 记录 `covers`、`preserves`、精确 commit（没有 commit 时记录可复核 diff）、命令/退出码、证据、日期和剩余风险。最终报告包含 changed files、合同映射、实际验证、未验证项和 TODO 状态。没有用户授权时不提交、发布、部署或改变仓库外状态（⟵ 边界3）。

## STOP

只在触及硬边界时停下问用户（⟵ 边界7）：产品行为、Acceptance 或已确认 Design Invariant 需要变化（⟵ 边界1）；既有用户修改无法安全保留（⟵ 边界2）；需要未授权的破坏性/外部动作（⟵ 边界3）；数据迁移、安全或权限风险超出已确认范围；或验证只能靠伪造/跳过（⟵ 边界5）。代码文件比预期更多、需要修改共享组件或需要重构本身不构成 STOP；更新 Design/TODO 并继续整体实现。
