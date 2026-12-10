---
name: interaction-flow-review
description: "审查多步骤交互的时序与状态机时使用：「挖掘一下当前交互有什么问题」「这个流程会不会有问题」，以及异步回调、取消恢复、loading 卡住、重复提交、late event 或重启后的状态归属。检查状态机、焦点归属与失败出路闭环。"
---

# 交互流程 Review

> 模式：`REVIEW`；可读用户旅程定义、代码、测试与获准运行环境；可在 scratchpad 编写一次性复现脚本（见「证据升级」）。
> 写入：写 active change `exploration.md` §7（交互风险）；产出按下方路由表分发；不改产品状态、Acceptance 或业务代码。
> 证据：evidence 与 verification 标注按公共词表 `.agents/docs/evidence-levels.md`；severity 与 finding 编号按公共词表 `.agents/docs/severity-levels.md`；未实际运行不得标 `REPRODUCED`（⟵ 边界5）。
> 确认：本 Skill 不签发「验收通过」——正式验收结论只由 `project-verify` 给出。

把交互当成状态机审查，不要只看单个按钮或单个 React state。「交互」包含界面背后的业务容错状态机——进程与任务的失败出路、超时重试与降级阶梯、半成品产物、持久化与重启还原：用户感受到的容错问题大多产生在 Main/服务侧，只在界面层收口，审查停在文案层等于没审。目标是找出用户动作之后所有可见状态、内部状态、异步事件和退出条件是否一致。

## 工作流

1. 定义用户旅程：
   - 入口动作：点击、提交、确认、取消、快捷键、拖拽、粘贴、native 回调。
   - 结束条件：成功、失败、取消、超时、切页、卸载、后台任务完成。
   - 受影响界面：输入框、Composer、Transcript、Modal、Toast/Header 状态、Sidebar 状态、按钮 disabled/loading、焦点、selection/caret、aria 文案。
   - 若 `USER_PROFILE.md` 中已确认的单手使用、技术熟练度、注意力环境、辅助能力或设备限制会改变旅程预期，读取相关 Profile Pack 并纳入审查；普通竞态、late event 或状态清理审查不默认读取整份画像，也不据画像扩大 acceptance。

2. 按需编排探索：
   - 编排前先声明预算：旅程数、Subagent 数量与模型档位，与改动范围相称。窄范围、单一旅程留在当前 Thread 串行完成，不为小改动跑满编制。
   - 主会话先冻结同一份旅程骨架：基线版本、入口与终态、事务边界、状态/事件命名、受影响界面、证据性质 `STATIC/RUNTIME/INFERRED` 和运行验证状态 `REPRODUCED/NOT_REPRODUCED/UNTESTED`。
   - 代码面较广或有竞争因果模型时，优先并行使用一次性只读 Subagent 做正交探索：`State Mapper` 追踪 writer/reader/cleanup/guard，`Timeline Challenger` 构造重复触发、取消、切页和 late-event 序列，必要时 `Test Auditor` 映射测试与未覆盖 transition。也可按真正独立的纵向旅程切片；不要只按文件、组件或前后端分工。
   - 每个 Subagent 返回 `journey/transition id`、事件序列、状态 writer→reader、guard/cleanup、具体 `file:line`、用户可见症状、证据类型、反证、未知和未测条件；未运行不标记为 reproduced（⟵ 边界5）。需要插桩或修改测试时，另行授权精确写入路径。
   - 只有用户已授权使用 Thread、通过 [Thread 执行合同](../../docs/threads.md) 的能力/独立性/持续价值门槛，且需要跨轮保留浏览器、GUI、终端、登录态或真实设备复现时，才把一个高风险、可证伪假设升级为 Explorer Thread。绑定精确 baseline、单一场景、运行条件、证据要求和停止条件。
   - 不要为填满并发槽位制造切片。共享同一账号、窗口、端口、数据库、权限弹窗或 mutable fixture 且无法隔离的动态复现改为串行执行。没有可用 Thread 或 Subagent 时，主会话按相同 lenses 串行完成。
   - 主会话是唯一编排者和最终合成者：合并跨组件状态机，检查各切片交界处，按根因与 transition 去重，把 severity 与 finding 编号统一映射到公共词表，保留冲突与未知。不投票，也不因多个 Agent 重复报告而提高证据等级（⟵ 边界4）；局部 `PASS` 不等于端到端通过。
   - 复核证据链是发布前的固定动作（⟵ 边界5）：每条 P0/P1 finding 发布前，主会话亲自打开其关键 `file:line` 复核一次；对「死代码 / 无引用 / 不存在」类否定性断言，确认其搜索范围覆盖了全部相关侧（如 renderer 与 main、`src/` 与 `electron/`），单侧 grep 不支持否定结论。

3. 盘点状态来源：
   - UI state：`useState`、store、reducer、derived state。
   - mutable ref：`useRef`、实例字段、pending promise、timer、subscription。
   - 外部状态：IPC/native helper/browser API、后端请求、系统权限、持久化状态。
   - 视图状态：active route、active thread、active project、modal stack、unmount/remount、`document.activeElement`、输入 selection。

4. 跟踪事件顺序：
   - happy path。
   - 重复点击、双击、Enter 与按钮同时触发。
   - active 状态中提交或确认。
   - pending 状态中取消。
   - 点击输入区旁的图标按钮后，焦点是否被按钮抢走，后续键盘输入/语音 partial 是否仍有明确输入目标。
   - submit/cancel/unmount 之后 late event 到达。
   - allow/deny、error、unsupported、timeout。
   - 空态切到详情态、列表切到详情、线程/路由切换。
   - 业务容错序列：进程 spawn 失败、启动/构建超时、重试阶梯用尽、外部删改受守护的资源（目录、产物、配置）、强退留下的半成品、重启后的状态还原、后台任务与页面生命周期交错（切页/关窗时任务该续该停）。

5. 检查不变量：
   - 提交/确认动作要形成事务边界。
   - state 与 ref 要一起清理或一起保留。
   - late event 要能被 session id、generation、request id 或 abort signal 失效。
   - cancel 不只是改 UI，还要阻止旧回调继续写状态。
   - loading、disabled、status text、aria-label 要描述真实可执行动作。
   - 乐观 UI 要有失败反馈、回滚或重试路径。
   - 切页或 unmount 后不再写入错误视图。
   - 输入框清空、保留、恢复应是产品意图，而不是时序偶然。
   - 输入型交互的辅助按钮（语音、附件、发送、模型、权限等）要明确焦点归属：若后续文字应进入输入框，按钮不永久抢走焦点——在 `mousedown` 阻止默认聚焦，或在动作开始/渲染后恢复 input focus 与 selection。
   - 异步文本写入要有显式目标：受控 value/draft range、active composer/thread、caret/selection 要一致；不依赖“当前碰巧聚焦的元素”。
   - 每个失败终态要有界面出路：重试、降级或重新定位至少一个可点且真实生效；没有出路的报错视为 finding。
   - 失败原因链路要有消费者：错误码/错误消息从产生点到渲染层每一跳都有人读；被 `.catch(() => undefined)` 类兜底吞掉的失败结果视为断链。
   - 重试阶梯用尽后转入明确的降级出口，不循环重跑同一条已知失败路径。
   - 未知状态不冒充结论（⟵ 边界4）：真实状态到达前只显示过渡态，不渲染「未初始化」「已停止」等带可操作按钮的假状态。
   - 持久化状态的重启语义明确：哪些恢复、哪些清空、清空是否需要向用户交代，都是产品意图而非实现偶然。

6. 给出证据：
   - 引用具体文件和行号。
   - 指明写状态的位置和读状态的位置。
   - 指明焦点/selection 的保存、恢复或有意转移位置。
   - 写清楚事件顺序如何导致用户可见问题。
   - 给出复现步骤、期望行为、实际行为。
   - 说明已运行的验证，以及无法验证的真实设备/权限/网络条件。

## 证据升级

`STATIC`/`INFERRED` 与 `REPRODUCED` 之间有一个低成本中间档：在 scratchpad 编写一次性复现脚本（fake 依赖、时序桩、损坏 fixture）或运行现有测试，即可把发现升级为 `RUNTIME` / `REPRODUCED`。此路径不改仓库文件、不需要 Explorer Thread 授权；能当轮用脚本坐实的 P0/P1 不要停留在 `UNTESTED` 等待 GUI 走查。只有需要跨轮保留浏览器、GUI、登录态或真实设备复现时才升级为 Explorer Thread（见工作流 2）。需要把脚本沉淀为仓库测试时，交 `project-work` 按正常流程落盘。

## 输出格式

先列 Findings，按严重程度排序。每条包含：

- id：`IFR-NN`（公约见 `.agents/docs/severity-levels.md`；change 内稳定不复用，Subagent 的临时编号在合并时统一改写）
- severity：`P0/P1/P2/P3`（定义见同一词表）
- file:line
- evidence：`STATIC/RUNTIME/INFERRED`
- verification：`REPRODUCED/NOT_REPRODUCED/UNTESTED`；只有实际运行成功才可标记 `REPRODUCED`
- 用户可见症状
- 根因
- 复现路径
- 推荐修复
- 验收标准

然后列（每节必填；确无内容时写明「无」及原因）：

- 守住的 Guard：已被正确挡住的竞态与容错路径，附 file:line——它们是修复时「不可破坏」的边界，与 Findings 同等重要。
- Open Questions：产品裁决类（需要用户拍板的行为取舍）单独标出，走下方路由。
- Test Gaps
- Suggested Verification：按验证成本排序，现有测试或一次性脚本可坐实的排在 GUI 走查之前。

## 产物路由

前置：change 缺 `product.md` 容器时，先请 `product-spec` 建容器（纯迁移、不新增产品事实），再落盘。`aligned_at` 已写入的 change：§7 属证据附录，只追加发现、不改已对齐的方案与范围时不触发签名失效（见 `product-spec` 签名条款的例外）；发现若推翻已对齐结论，如实报告并由 `product-spec` 走签名失效流程。

审查完成后按下表分发，不自行签发「验收通过」：

| 产物 | 路由 |
| --- | --- |
| `REPRODUCED` 且命中现有 AC | `project-work` 在 active change `TODO.md` 记 `T-`（covers 对应 AC） |
| `REPRODUCED` 但无 AC 覆盖 | 请 `product-spec` 补 Acceptance；探索期（`aligned_at` 为空）可直接补 `product.md` 草稿 |
| `INFERRED` / `UNTESTED` | 只落 `exploration.md` §7（交互风险），不进合同 |
| 产品裁决类 Open Question | 请 `product-spec` 在 `product.md` 记 `Q-`；涉及方向比较时经 `product-discovery` |
| 守住的 Guard | 落 `exploration.md` §7；修复相关 `T-` 引用为「不可破坏」约束 |
| Test Gaps / Suggested Verification | 交 `project-verify` |

回合收口前合并调用 `change-report` 更新 `view.html`。

如果没有发现问题，也要说明剩余风险，例如真实设备、系统权限、慢网络、屏幕阅读器、跨窗口状态未实测。

## 何时读取 References

- 需要系统化找异步状态机坏味道时，读取 `references/async-state-smells.md`。
- 需要输出验收矩阵、QA 脚本、焦点/键盘专项或手工验收步骤时，读取 `references/acceptance-scenarios.md`。

## 验收底线

以下是交互流程可被验收的底线条件（本 Skill 据此提出待验收场景建议；「通过」由 `project-verify` 签发）：

- start、active、success、error、cancel、timeout 都有定义。
- 每个异步回调都有作用域或可取消机制。
- submit/confirm 之后旧事件不能重新写入当前输入或状态文案。
- 输入状态、ref、selection、draft、autocomplete 的清理是一致的。
- 按钮 disabled/loading 与真实可执行动作一致。
- 焦点、selection 和键盘行为可预期；触发辅助按钮后仍能继续在预期输入目标输入。
- aria-label/title/status text 与当前动作一致。
- 每个失败终态在界面内有真实出路；错误信息链路从产生点到界面有消费者。
- 至少覆盖一个竞态或 late-event 测试；无法自动化时提供明确手工验收步骤。
