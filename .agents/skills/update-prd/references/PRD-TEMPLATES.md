# PRD 模板

本文件提供可复用模板。使用时根据项目事实删改，不要机械填充空章节。`prd/` 只写 as-built 现状，模板不含 Planned 段位。

## `prd/README.md`

```markdown
# 产品文档

> 产品用户画像：[`USER_PROFILE.md`](../USER_PROFILE.md)。本目录不复制画像正文。

## 项目概览

<用 3-5 句话说明当前产品是什么、现在做到什么程度；“服务谁”只做一句摘要并指向 USER_PROFILE.md。>

## 模块索引

| 模块 | 状态 | 产品摘要 | 产品设计 | 技术文档 |
| --- | --- | --- | --- | --- |
| <模块名> | 已实现 / 部分实现 | `<module>/README.md` | `<module>/design.md` | `<module>/technical.md` |

## 关键决策

- <跨模块的长期有效决策；模块内决策写各模块 README>

## 在途计划

> 计划与欠账不在 PRD 维护。在途 change 见 [`changes/active/`](../changes/active/)，
> 索引见 [`changes/INDEX.md`](../changes/INDEX.md)，验收欠账见 [`changes/deferred/`](../changes/deferred/)。

## 文档规则

- `prd/architecture.md` 描述模块关系、核心产品对象与全局用户旅程。
- `prd/<module>/README.md` 描述产品状态和用户流程。
- `prd/<module>/design.md` 描述现状产品设计、对象、IA、旅程和交互状态（只写 as-built）。
- `prd/<module>/technical.md` 描述实现细节和调试上下文。
- 根目录 `USER_PROFILE.md` 描述产品为谁服务，是画像唯一事实源。
- 验收契约在 change 侧：`changes/<id>/ExampleMapping.md`。
```

## `prd/architecture.md`

````markdown
# 产品架构

## 模块关系

```text
<模块A> --<关系>--> <模块B>
```

<每条关系一句话：为什么关联、数据/流程怎么流动。>

## 核心产品对象

| 对象 | 归属模块 | 一句话职责 |
| --- | --- | --- |
| <对象> | `<module>` | <职责> |

## 全局用户旅程

<入口 → 跨模块的关键路径 → 结果；只写主旅程，模块内细节链接到各模块 design.md。>
````

## 模块 README

````markdown
# <模块名>

## 模块定位

<这个模块解决什么问题，用户为什么需要它。>

## 当前已实现

- <用户可见能力 1>
- <用户可见能力 2>
- 入口：<页面、按钮、菜单或触发方式>

## 产品设计

- 当前信息架构、对象规则、用户旅程和交互状态：见 [`design.md`](design.md)。
- 主路径摘要：<入口 → 核心动作 → 结果>

## 还没做什么

- <关键缺口，详细任务见对应 change 的 TODO.md>

## 关键决策

- <为什么这样做，或者为什么暂时不做某方案>

## 关联模块

- `<other-module>`：<关联原因>
````

## 模块产品设计

`prd/<module>/design.md` 使用 `.agents/skills/product-design/references/module-design-template.md`，不要在此维护第二份完整模板。最低要求：

- 只写代码支持的现状（as-built），不写计划；
- 对象与规则、信息架构、主旅程、状态、页面/组件、i18n、低保真图示、证据与未知；
- TODO 只保留链接，不复制正文。

## 技术文档

````markdown
# <模块名> 技术文档

## 代码入口

| 路径 | 作用 |
| --- | --- |
| `<path>` | <为什么与本模块相关> |

## 数据结构

- `<type/schema/store>`：<字段和用途摘要>

## 调用链路

```text
<入口>
  -> <组件/服务>
  -> <API/IPC/第三方服务>
  -> <成功/失败状态>
```

## 日志与调试

- 调用入口：<应记录什么>
- 关键参数摘要：<脱敏摘要，不记录敏感原文>
- 成功结果：<应记录什么>
- 失败原因：<应记录什么>

## 测试与验收

- 自动测试：`<test-file>`
- 稳定选择器：`data-testid="<id>"`
- 手动验收：<步骤>
- 跳过/阻塞：<原因，没有则写“无”>

## 边界情况

- <空态、错误态、权限、网络失败、降级逻辑>

## TODO 对应项

- `TODO.md`：<相关条目或章节>

## 最近同步

- commit：`<sha>`
- 日期：`YYYY-MM-DD`
- 变化摘要：<本轮 diff 对本模块的影响>
- 待确认：<没有则写“无”>
````

## 模块 `sync.json`

```json
{
  "lastPrdSyncCommit": "<sha>",
  "lastPrdSyncAt": "YYYY-MM-DD",
  "module": "<module>",
  "lastChangedFiles": [
    "<path>"
  ],
  "notes": "<本轮同步摘要>"
}
```

## 全局 `.product-spec-sync.json`

```json
{
  "lastPrdSyncCommit": "<sha>",
  "lastPrdSyncAt": "YYYY-MM-DD",
  "workflow": "incremental",
  "modulesUpdated": [
    "<module>"
  ],
  "notes": "<本轮同步摘要>"
}
```
