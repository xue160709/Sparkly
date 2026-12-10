---
name: project-verify
description: "用户明确要求正式验收、清理 changes/deferred/ 欠账，或 verify_policy 为 blocking 的 change 实现收工时使用：「正式验收一下」「按验收标准跑一遍」「清账」。逐条执行 Given/When/Then 写入精确版本证据并核销欠账。"
---

# Project Verify：正式验收执行

本 Skill 只执行 Acceptance、沉淀证据并按授权同步 change `TODO.md`；不扩大产品范围、不改 GWT 契约正文、不为通过而修产品代码（⟵ 边界1、边界4）。正式验收是**偶发且默认不做**的动作；日常 ATDD 自检由 `project-work` 完成。

命令行、单元、集成和无需持久 UI 状态的检查由当前 Thread 完成。真实 UI、GUI、跨窗口或需要跨轮保留运行态的验收使用独立 Verifier Thread，并绑定精确 `verify_commit`；未提交产品改动不混入该版本的结论。失败先交给 `project-debug` 或实现流程，修复形成新 commit 后重新验收。

Agent 自行打开浏览器走查只能算本轮 smoke evidence；只有按 GWT 场景逐条执行，并把精确 commit、命令/退出码与证据写入 change `TODO.md`、`TESTING_CHECKLIST.md` 或 `test-results/`，才允许勾选覆盖该 Acceptance 的 TODO（⟵ 边界5）。**GWT 唯一事实源是 `changes/<id>/ExampleMapping.md` 中带 `AC-*` 的例子**；GWT 正文永久不写本轮 PASS/FAIL，执行状态只存在验证证据中。

本 Skill 管“怎么测、测什么、证据如何落地”。验收失败后的根因排查和修复交给 `project-debug`；修完后回到本 Skill 复验，不把“已修复”直接当成“已验收”（⟵ 边界5）。如果用户只是要测试规范、`data-testid`、`TESTING_CHECKLIST` 或 Playwright 步骤，而不是正式验收，优先在开发/自检流程中按本 Skill 的 references 做测试准备，不写正式验证结论、不打 TODO 勾。

## 两条进入路径

### 入口一 · 增量 Verify（`blocking` 档收工时自动触发）

1. 只执行本次 change 涉及或受影响的 `AC-*`，不从零重跑全产品。
2. 绑定当前实现 commit 为 `verify_commit`。
3. 复用已有自动化证据，不对已有测试覆盖的场景重复用人工或 Agent 从头走一遍。
4. 全部 PASS → 交 `product-spec` 置 `verified`，change 方可归档；有 FAIL → 交 `project-debug`，修复形成新 commit 后重验。
5. 本入口由 `project-work` 在 `blocking` 档收工时自动调用，不需要用户再次指令。

### 入口二 · 按 `deferred/` 目录批量核销（欠账清算）

**触发**：用户主动说「清账」「把欠的验收跑一遍」；不由任何发布语句自动触发。

1. 先读 `changes/deferred/` 下各 change `product.md` frontmatter 的 `verify_debt`，收齐 `AC-*` 并**去重**（重叠的只跑一次）；再按这份清单定向取各目录 `ExampleMapping.md` 里对应的 GWT 正文，不整份通读、不需要翻 archive。
2. 绑定单一 `verify_commit` = 当前 HEAD（不是各 change 的 `impl_commit`）。一次环境准备，一次执行。
3. 逐条执行 GWT；证据写 `test-results/verification-summary.md` 一份批量摘要，并在移入 `archive/` 之前向 `changes/deferred/<id>/TODO.md` 追加一行证据指针（`archive/` 恒只读 ⟵ 边界6）。
4. 失败项**先归因再定性**：按各 change `impl_commit` 与后续 change 的归档记录追失败原因——能指认某个后续 change **合法改变了同一处产品语义**的，结果记 `SUPERSEDED_BY <change-id>`（写入 `verification-summary.md`，并从该 change 的 `verify_debt` 移除），不算回归、不交 `project-debug`；指认不出取代来源的失败仍按回归处理交 `project-debug`，修复后重验。`SUPERSEDED_BY` 要点名取代 change，不是无条件作废出口（⟵ 边界5）。对应 change 目录留在 `deferred/`（部分通过时仅更新其 `product.md` 的 `verify_debt`；`INDEX.md` 不随部分核销刷新，允许滞后）。核销发现 PRD 描述与实际不符时不重同步，PRD 允许陈旧。归因手法：按各 change frontmatter 的 `impl_commit` 时序二分，定位是哪个 change 引入的回归；该 change 的 `design.md` / `exploration.md` 就在同一目录。
5. 核销结果交 `product-spec` 执行 frontmatter 更新与整目录移入 archive（本 Skill 不动 `deferred/` 目录，⟵ 边界2）。

## 渐进式加载

主文档只保留通用流程；按场景读取 reference，不要一次读完。

| 场景 | 读取 |
| --- | --- |
| 浏览器自动化、Playwright CLI/Python、截图、console 日志 | `references/browser-playwright.md` |
| 规划或补交互元素选择器、`data-testid` | `references/selector-and-testid.md` |
| 非 UI 逻辑、API/IPC/background、脚本、数据转换验收 | `references/non-ui-verification.md` |
| 生成或更新 `TESTING_CHECKLIST.md` | `references/checklist-template.md` |
| 生成跨 Agent 验收交接摘要 | `references/verification-summary-template.md` |
| Verifier Thread 版本合同、独立性和资源隔离 | `references/parallel-verification.md` |
| 主框架 Next.js | `references/nextjs.md` |
| 主框架 Electron | `references/electron.md` |
| 主框架 vite-web-extension / Chrome Extension | `references/vite-web-extension.md` |

## 验收范围与自检前置

默认验证 active change `TODO.md` 本轮条目所覆盖的 `AC-*`（入口一）或 `deferred/` 汇总的欠账 `AC-*`（入口二）；用户要求“全部验收/打勾”、首版交付时再全量。最终汇报说明 Acceptance ID 范围和实际运行的命令/动态验证。

## 证据类型

验收记录中标明证据类型，便于判断它是一次性走查还是可重复资产。

| 类型 | 含义 | 可否直接回归 |
| --- | --- | --- |
| `static` | lint / test / typecheck / build（按需）命令输出 | 取决于命令是否纳入 scripts / CI |
| `browser-smoke` | Agent 临时浏览器走查、截图、console/network 摘要 | 否，需要人工或 Agent 复跑 |
| `e2e-test` | 已写入项目的 Playwright / E2E 测试 | 是，优先推荐沉淀核心主流程 |
| `unit/integration` | 单元测试、集成测试、fixture 断言 | 是 |
| `manual` | GUI/插件加载等需要人工确认的步骤 | 否，不能无证据打勾 |
| `skipped` | API Key、GUI、外部服务等条件不足 | 否，TODO 保持 `[ ]` |

## 正式验收流程

### 1. 读合同

- 读取范围内 change 的 `product.md`、`design.md` 和 `TODO.md`，确认 change revision、`covers`、`preserves: DI-*`、运行入口与外部约束。
- 读取 `GUARDRAILS.md`（若存在）：只核对 acceptance 中引用的严格 `GR-xxx` 是否仍有效；不临时把“尽量不要”或“现在先不做”扩成验收范围（⟵ 边界1）。
- 读取本轮范围的 `changes/<id>/ExampleMapping.md`（**带 `AC-*` 的例子 = 主合同**，逐条执行其 GWT 场景）。
- 读取 `package.json` scripts 和锁文件，确认包管理器与命令。
- 确认验证范围：入口一默认本轮 TODO 覆盖的 `AC-*`；入口二按 `deferred/` 汇总；调用方可明确写“仅验证 AC-XXX”。
- 记录精确 `verify_commit`、工作区 dirty 状态、Acceptance revision、运行目标和外部依赖。若需要真实 UI/GUI，读取 `references/parallel-verification.md` 后建立绑定同一 commit 的 Verifier Work Order；平台接口名不写进本 Skill。
- 无 `TESTING_CHECKLIST.md` 时，按本轮范围读取 `references/checklist-template.md` 生成证据清单（指向 Acceptance ID，不复制契约）。

若 Acceptance 缺失或场景空泛，停止并交给产品规格单写者补齐、确认；不能现场发明通过标准（⟵ 边界4）。

### 2. 静态验证（默认不跑 build）

按项目 scripts 依次跑可用命令：

1. `lint`
2. `test`
3. 类型检查（script 或 `tsc --noEmit`）

若脚本不存在，记录 `⚠️ 未提供该 script`，并在 TODO 后续项建议补齐。失败要写入验证记录；UI 动态项和非 UI 功能项不得无证据打勾（⟵ 边界5）。

`build` 不作为默认验证项。只有用户明确要求、发布/打包、验证构建产物、确认浏览器插件加载目录或项目 TODO 明确要求时，才按需执行并记录结果。

### 3. 动态验证

1. 按主框架只读一份框架 reference。
2. 需要浏览器或 Web UI 时，先读 `references/browser-playwright.md`，完成 CLI/降级准备与 `test-results/`。**优先复用机器已装的完整 chromium**（`channel:'chromium'` 或系统 `channel:'chrome'`），避免每轮 `npx playwright install` 重复下载；缓存没有完整 chromium 时才装一次。
3. 需要非 UI 验收时，按 `references/non-ui-verification.md` 执行对应测试、curl/CLI smoke 或日志证据采集。
4. 启动 dev / preview / 按需构建产物，记录实际 URL、端口、扩展输出目录或 GUI 限制。
5. 按 `ExampleMapping.md` 的 `AC-*` 场景逐条执行；每个通过场景要有命令输出、测试结果、截图、console/network 证据或明确的人工/半自动证据。
6. API Key 不可用时，只验未配置态、错误态、localStorage/chrome.storage 保存逻辑；真实远程生成场景标 `⚠️ 跳过`。
7. 失败项先记录证据；入口二先归因（`SUPERSEDED_BY` 判定），需要修复时交给 `project-debug`，修完再回到本 Skill 复验。
8. 核心主流程若多次依赖 `browser-smoke` 才能确认，应在 TODO 后续项建议沉淀为正式 Playwright / E2E 测试。

### 4. 写回 TODO 与证据

`ExampleMapping.md` 保持纯合同，不写实现状态。对每个执行场景在 change `TODO.md` 或 `test-results/verification-summary.md` 记录：Acceptance ID、change revision、`verify_commit`、日期、证据类型、命令/退出码、结果、证据路径与剩余风险。

- 覆盖某 TODO 的全部适用 Acceptance 与 Design Invariants 都有当前版本 PASS 证据，才把任务置为 `[x]`（⟵ 边界5）。
- 有 FAIL、SKIPPED、未执行或过期 revision 时保持 `[ ]`，写清原因和下一步。
- 同步 `TESTING_CHECKLIST.md` 和按需生成 `test-results/verification-summary.md`；它们只保存执行证据，不复制 GWT。

不修改验收正文迎合实现，不无证据勾选 TODO（⟵ 边界4、边界5）。

### 5. 汇报

汇报 change/revision、验收范围、通过/失败/跳过/SUPERSEDED 数量、证据类型、阻塞项、关键命令结果、TODO 与 `test-results/` 路径。若阻塞会影响归档或核销，明确说明先由 `project-debug` 修复再复验。

验证记录模板见 `references/verification-summary-template.md`。多范围真实 UI 验收只有在 commit、数据、运行态和证据目录都可隔离时才并行；版本合同与隔离要求见 `references/parallel-verification.md`。

## 与其它 Skill 的关系

- `project-work`：负责实现、预埋稳定 selector 与开发自检；`blocking` 档收工时自动调用本 Skill 做增量 Verify。
- `project-debug`：负责失败项排查、加探针、最小修复；修完回到本 Skill 复验。本 Skill 不直接修 bug。
- `product-spec`：单写 Acceptance 正文、change status、`deferred/` 目录移动与正式产品状态；本 Skill 不凭空扩写范围（⟵ 边界2）。
- 本 Skill 模型可调用，但正式验收仍是偶发且默认不做的动作——进入条件（用户明确要求、`blocking` 档收工自动触发、用户说「清账」）写在正文前置条件与 description 触发句里，不靠调用策略设防，也不写排除条款。

## 自检

- [ ] 已确认进入路径（增量 / 批量核销 / 用户显式要求）与验证范围，并以 `changes/<id>/ExampleMapping.md` 带 `AC-*` 的例子为主合同。
- [ ] 已记录精确 `verify_commit`；真实 UI/GUI/跨窗口验收由绑定该 commit 的 Verifier Thread 执行。
- [ ] 已读范围内验收契约和对应框架 reference。
- [ ] 已区分一次性 smoke evidence 与可重复项目测试。
- [ ] UI 动态验证前已读 `browser-playwright.md` 并准备 `test-results/`。
- [ ] 触及交互元素时已按 `selector-and-testid.md` 检查稳定选择器。
- [ ] 触及非 UI 逻辑/API/IPC/background/脚本时已按 `non-ui-verification.md` 检查测试或 smoke 证据。
- [ ] 静态验证已跑并记录。
- [ ] 验证记录与最终汇报已说明验收范围和实际验证动作。
- [ ] 未把 `build` 当成默认验证项；如已执行，已说明触发原因。
- [ ] `AC-*` 场景已逐条执行，GWT 正文未被写入 PASS/FAIL 或实现细节。
- [ ] 入口二失败项已先归因：`SUPERSEDED_BY` 均点名取代 change，其余按回归处理。
- [ ] 已按 Acceptance 与 Design Invariants 结果同步 change TODO；`TESTING_CHECKLIST.md` 只记录证据未复制契约。
- [ ] TODO、`TESTING_CHECKLIST.md` 与 `test-results/` 的 commit、revision 和结果一致。
- [ ] 必要时已写 `test-results/verification-summary.md` 作为跨 Agent 交接摘要。
- [ ] Verifier 未修改产品代码；修复后的新 commit 已重新验收。
