# Thread 执行合同

## 宪法式边界

- 用户决定目标与产品边界；范围、规则、共享合同或完成定义变化须升级确认。
- 安全、隐私、权限、破坏性操作与对外动作按实际授权执行。
- 不覆盖、清理或伪装用户已有改动；共享文件与产品状态始终单写。
- 冻结的跨模块接口、协议、错误语义与 Acceptance 不静默修改（⟵ 边界1、边界2）；合同缺口立即 STOP（⟵ 边界7）。
- 未实际验证不得声称完成（⟵ 边界5）；失败、跳过、降级、未知与模拟证据如实保留（⟵ 边界4）。
- 模型草案不是用户已确认的产品事实。
- 证据等级不因对话升级；写入边界不因对话扩大；裁决权不因对话下放。

Thread 与 Delegated Subagent 按治理语义区分，而不是按 UI 或固定工具名单区分：前者是有独立基线、恢复价值和可继续审核的持久工作单；后者是父任务一次性消费的短期认知分工，默认只读或 response-only。实际能力取决于当前运行表面和授权。需要跨轮保留浏览器、GUI、终端或登录态时使用主 Thread 或独立工作 Thread，不能用静态推断冒充运行结果。

创建独立工作单前过三道门：执行位置具备能力；目标、事实源、合同、基线、授权边界、证据和 STOP 足够独立；该对象值得被恢复、追问或单独验收。写工单成本高于任务本身时留在主 Thread。

用户明确说 `Thread`、`Threads`、Codex task 或新建任务时，用 `create_thread` 创建用户可继续访问的 Codex Thread，不用 `spawn_agent` 替代（⟵ 边界4）；用户说 subagent/智能体时反向适用。创建结果若出现智能体标识而非 Thread 标识，应停止并改用正确产品对象。

## 角色、模式与状态

当前任务收到上游工单或协调任务标识时是 worker；用户在当前任务授权使用 Threads、委派或自动推进时是 coordinator；否则是 standalone。只有获授权的 coordinator 可以创建工作 Thread；worker 和 standalone 不创建、不转派、不扩大工单（⟵ 边界3），与模型名称无关。

| 模式 | 目标 | 写入边界 |
| --- | --- | --- |
| Explorer | 发现事实与可能性 | 业务代码只读；只写自己的调查证据；观察、项目事实、推断、模拟、未知分开 |
| Builder | 交付已确认 Product / Design / Acceptance | 对整体结果负责，可修改授权工作区内所有必要文件；产品或设计合同缺口 STOP（⟵ 边界7） |
| Verifier | 证明精确版本满足合同 | 不改产品代码迎合验证；只写证据，不改 Acceptance |

模式是工单权限，不是固定身份。状态统一为：`planned → running → reported → reviewed → accepted | rejected | revision_required`；`running` 也可到 `stopped | failed → reviewed`，但 stopped/failed 永远不能 accepted。worker final 仅是 reported；协调者核对 change revision、既有改动、Acceptance/Design 映射、命令/退出码和未验证项后才可接受。

## 选择与执行边界

主 Thread 保留用户意图、产品取舍、共享合同、跨模块裁决、Change Product/索引/正式 Spec 状态、结果审核与最终综合。默认由主 Thread 作为一个整体 Builder；读密集的竞争解释、静态审计和测试缺口可用一次性分工，真实运行调查用 Explorer Thread，精确版本的真实 UI/GUI 验收用 Verifier Thread。只有用户已授权、结果天然独立且隔离运行有持续价值时，才创建写入型 Builder Thread。

| 主导 Skill | 默认独立工作单触发 |
| --- | --- |
| `project-work` | 默认主 Thread 整体实现；运行事实未知时先 Explorer；天然独立且隔离收益明确时才用 Builder；高风险或真实 UI 再 Verifier |
| `product-problem-investigation` / `project-debug` | 需要复现、日志、GUI 或跨轮运行态 → Explorer |
| `user-perspective-review` | REAL 体验证据 → Explorer；SIMULATED 不升级 |
| `product-thinking-partner` / `product-design` | 高决策熵或需持久方案对话 → Design/Explorer；可点击变体 → throwaway Builder |
| `product-discovery` | UI 变体比较 → throwaway Builder；自身只路由和收敛 |
| `project-verify` / `code-review` | 精确版本的 UI、GUI、跨窗口或运行 finding → Verifier |
| `intent-decision` / `product-spec` / `git-commit` / `sync-demo-prototype` | 主 Thread 单写或直做，不创建独立工作单 |

这张表改变的是各 Skill 通过三道门后的默认执行位置，不绕过能力、独立性和持续价值判断，也不授权未获准的创建动作。

多个 writer 不在同一工作树同时写同一份文件（⟵ 边界2）。写入路径可证明互不相交时（如 `update-prd` 每个 worker 只写自己的 `prd/<module>/` 四件套）允许同树并行；路径可能重叠时使用独立 worktree/branch，并保证结果可独立验证；共享接口、Design Invariant 或 Product 变化回主 Thread 综合（⟵ 边界2）。Verifier 不与 Builder 协商通过标准；STOP 只报协调者（⟵ 边界7）。worker 可使用少量只读认知分工，但不转包交付、不创建写入型 Thread（⟵ 边界3）。

继续原 Thread 仅当 change revision、目标、基线和运行模式都相同，且只是补充信息、小修或重跑。任一改变，或 Explorer/Builder/Verifier 模式切换、旧上下文已污染时，新建 Thread。

## Work Order

写入、正式验收与精确基线技术调查使用 Work Order，至少包含：

```yaml
kind: explorer | builder | verifier
change_id: <id>
change_revision: <n>
goal: <可检查结果>
sources: {confirmed: [], as_built: []}
baseline: {base_commit: <sha>, dirty_state: clean | snapshot | excluded, dependency_commits: []}
hard_boundaries: []
implementation_freedom: []
acceptance_ids: []
design_invariant_ids: []
todo_ids: []
stop: []
completion: {result_commit: required, changed_files: required, commands: [], evidence: [], report: []}
```

Builder 的目标按结果和 Acceptance 定义，不提供文件权限清单；它可以修改完成目标所需的仓库文件，但不得覆盖用户既有修改（⟵ 边界2）或改变未确认合同（⟵ 边界1）。Verifier 追加 `verify_commit`、只读策略和证据路径；技术 Explorer 追加调查 commit、复现命令、只读策略和证据路径且不要求 result commit。dirty_state 要显式：clean 直接从提交开始；snapshot 先固化前置改动；excluded 不继承无关脏改动。local 适合单 writer、小改和高耦合集成；worktree 适合并行 writer、隔离实验、长任务与精确提交验证。

## Exploration Brief 与通信

轻量产品探索使用 Brief；绑定 commit、复现或正式运行证据时改用技术 Explorer Work Order。

```yaml
kind: exploration
change_id: <id>
change_revision: <n>
candidate_id: <stable-id>
goal: <问题与已确认目标>
sources: []
hard_boundaries: []
orthogonal_constraint: <正交探索约束>
evidence_rules: <证据分级>
peers: [{candidate_id: <peer>, exchange: [方案卡, 证伪问题, 探针结果]}]
eval: <发单时冻结的结构合同>
escalation_stop: []
completion_stop: []
report: [fork_points, evidence_pointers, unknowns, stop_reason]
```

默认通信拓扑是星型。只有 Brief 声明的稳定 peer candidate_id 可以在双方首轮 reported 后，由 coordinator 绑定正式 Thread 标识并 activation；此前不联系。交流只限声明的内容类型，不改变合同、Acceptance、Product、Design Invariants 或裁决权。每个 Change 只有一个主导 Skill 可开启通信。

唯一允许清单：DESIGN_DIALOGUE 和高熵 product-design 的方案 A↔B；DIALECTIC_EXPLORE 的定义 Thread 互问及 Critic→定义；复杂产品问题的因果模型 A↔B；REAL 体验的复走→原发现；复杂跨窗口/竞态下 interaction-flow-review 或 project-debug 的假设↔复现。product-discovery 只路由，不参与方案对话；未列关系一律不开。

`escalation_stop` 是越界、冲突或缺权时的异常停机条件；`completion_stop` 是探索已饱和或预算耗尽时的正常停止条件，最终都用 `stop_reason` 词表如实归因。

## 调度、回收与记录

创建前冻结目标、change revision、基线、Acceptance/Design Invariants、完成证据和停止条件。创建后保存可恢复标识，等待权威结果；worker 完成或停止上报后停住。协调者审核 reported，冲突自己裁决或带事实退回原 Thread；验收精确绑定结果版本。平台接口和字段只见 `.agents/docs/platform-adapter.md`。

执行机制在本文件，实际 Thread 状态留在平台，不复制进仓库状态机。持久事实只落在 active change 的 `product.md`、`design.md`、`TODO.md`：候选结果由主 Thread 综合进 Design，实施与验证证据归入对应 TODO。独立 Thread 应绑定 change/revision 和适用 Acceptance；没有持久价值的认知分工留在当前任务，不为其制造仓库文件。

模型和推理档位只见仓库根目录 `AGENTS.md`。新增常设规则要说明它改变的行为；事故先核对现有护栏，不自动增生规则。
