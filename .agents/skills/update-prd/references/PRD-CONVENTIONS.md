# PRD 写作规范

PRD 分为产品层和技术层；`changes/` 保存正在发生的 Product / Design / TODO。**`prd/` 恒是 `changes/` 的物化视图，只写 as-built 现状（Current），不写计划**：正式 PRD 是长期状态事实，active change 是本次变化边界，两者通过 revision 连接，不复制同一份 GWT——GWT 唯一事实源恒为 `changes/<id>/ExampleMapping.md`，`prd/` 不含验收文件。

## 推荐目录

```text
prd/
  README.md                 概览 + 模块索引 + 关键决策 + 在途计划指针
  architecture.md           模块关系、核心产品对象、全局用户旅程
  .product-spec-sync.json   全局机器同步状态
  <module>/
    README.md               产品状态与用户流程
    design.md               对象/规则/旅程/状态（只写现状 as-built）
    technical.md            代码入口/schema/调试
    sync.json               模块机器同步状态
```

说明：

- 根目录 `USER_PROFILE.md`：产品目标用户画像唯一事实源；`prd/README.md` 只放指针，模块文档只写与本模块相关的适用说明，不复制完整画像。
- `prd/README.md`：项目总览和模块索引，给人快速了解全局；「在途计划」只放一段指向 `changes/active/`、`changes/INDEX.md`、`changes/deferred/` 的指针，不复制内容。
- `prd/architecture.md`：模块关系、核心产品对象与全局用户旅程——回答「整体怎么关联」。
- `prd/<module>/README.md`：模块产品文档，描述产品状态和用户流程。
- `prd/<module>/design.md`：模块产品设计事实，只描述现状的产品对象、规则、信息架构、旅程、交互状态和低保真图示。
- `prd/<module>/technical.md`：模块技术文档，描述实现上下文和调试信息。
- `prd/<module>/sync.json`：模块级同步状态。
- 不设 `acceptance.md` 与 `decisions.md`：验收契约在 change 侧（`changes/<id>/ExampleMapping.md`），关键决策写模块 README。
- 模块四件套不挂在途 change 指针：「这个模块正在被改吗」去 `changes/active/` 查。

## 产品 README

目标：让产品、设计、开发新人或项目 owner 在 2 分钟内看懂。

建议章节：

1. **模块定位**：这个模块解决什么问题，为什么存在。
2. **当前已实现**：用户现在能做什么、入口在哪里；详细流程链接到 `design.md`。
3. **还没做什么**：只列关键缺口，详细任务放对应 change 的 `TODO.md`。
4. **关键决策**：为什么这样做，哪些方案暂时没选。
5. **关联模块**：与其他模块的产品关系。

写作要求：

- 少写代码细节，不贴大段接口和类型。
- 用产品语言解释能力和状态。
- 每个模块 README 默认控制在可快速浏览的长度；内容过多时拆到 `technical.md`。
- 不把未验证能力写成已实现，也不挂证据标注——验证状态看 `changes/deferred/` 与 change 的 `status`。
- 不把某个 change 的目标直接搬成当前事实。
- 不从代码反推或改写 `USER_PROFILE.md`；发现目标用户变化时转 `product-discovery`。

## 产品设计文档

目标：让产品、设计、开发和后续 Agent 准确理解模块“为什么这样工作、用户具体怎样操作”。模板唯一来源是 `.agents/skills/product-design/references/module-design-template.md`。

Current Design 至少覆盖：

1. 用户任务与入口。
2. 产品对象、归属、业务规则和生命周期。
3. 页面/区域信息架构与跨模块导航。
4. 从入口到结果的用户旅程。
5. 默认、空、编辑、提交中、成功、失败、取消、撤销、权限等适用状态。
6. 页面与组件行为、文案/i18n、键盘/焦点和响应式约束。
7. Mermaid/ASCII/低保真结构图，以及代码证据与未知项。

写作要求：

- **只写 Current**：`prd/` 没有放计划的位置。待实现设计留在 change 侧（`design.md` 与 `TODO.md`），归档后由 `AS_BUILT_SYNC` 投影进来。
- 不把审美偏好或改进建议写成当前事实；未确认设计观察交回 `product-discovery`。
- README 只保留摘要和 design 链接，technical 负责代码映射。

## 技术文档

目标：让开发人员、维护者和后续 Agent 能准确定位代码、继续开发和调试。

建议章节：

1. **代码入口**：页面、组件、API、IPC、后台任务、配置文件。
2. **数据结构**：核心类型、schema、状态字段、持久化位置。
3. **调用链路**：API/IPC/第三方服务请求、关键参数摘要、成功/失败结果。
4. **日志要求**：调用入口、关键参数摘要、成功/失败、错误原因；不记录 API Key、Token、用户隐私原文（⟵ 边界3）。
5. **测试与验收**：测试文件、`data-testid`、手动验收步骤、已知跳过原因。
6. **边界情况**：降级逻辑、空态、错误态、权限、网络失败、浏览器/系统差异。
7. **TODO 对应项**：与 `changes/active/<change-id>/TODO.md` 的任务编号或条目关系。
8. **最近同步摘要**：本轮 diff 影响、同步 commit、未确认点。

## 代码引用

- 使用相对仓库根目录的路径：`app/page.tsx`、`src/lib/store.ts`。
- 产品 README 只列关键入口和少量核心文件。
- 技术文档可列完整相关文件，并说明每个文件为什么重要。
- 写入前快速确认路径存在；不存在时标注“待确认”。

## 图示

- 产品 `design.md` 使用 Mermaid/ASCII/低保真线框表达对象关系、用户旅程与状态。
- README 只在确有必要时保留一行主路径摘要。
- 技术文档可用更详细流程图说明调用链。
- 不强制使用 Mermaid；若项目当前规范要求 ASCII，遵守项目规范。

## TODO 差距

change 的 `TODO.md` 是未完成任务入口。同步中发现以下内容时写回适用 change 的 TODO（或提示建 change），不落在 `prd/`：

- 原始目标中未实现或部分实现的功能。
- 代码中发现但 PRD 未覆盖的后续任务。
- 验证失败、跳过或阻塞项。
- 用户明确延后的功能。

未经用户确认的设计偏好、审美建议或新方向不属于 TODO 客观差距；先作为设计观察交回 `product-discovery`。

PRD 可以简要写“还没做什么”，但具体下一步要落在适用 change TODO 中。
