# 模块 `design.md` 模板

根据模块事实删减空章节，不机械填充。

````markdown
# <模块名> 产品设计

## 文档状态
- Current 同步 commit：`<sha>`
- 同步日期：`YYYY-MM-DD`
- 产品用户画像：`USER_PROFILE.md` 或项目等价事实源

## Current Design（当前实现）

### 用户任务与入口

### 现有能力与复用图
- 入口 / 调用方：`<path>`
- 共享组件 / 服务 / 数据模型：`<path>`
- 直接复用：
- 需要扩展或适配：
- 确实独立且不能复用：<原因；没有则写“无”>

### 产品对象与规则

### 信息架构

### 主用户旅程
```text
<用户动作 -> 系统反馈 -> 结果>
```

### 交互状态

### 页面与组件

### 文案与 i18n

### 低保真结构
```text
<当前结构图>
```

### 证据与未知
- 代码证据：`<path>`
- 未知：无 | <待确认>

## Design Invariants

| ID | 必须保持的结构结果 | 原因 | 验证方式 |
| --- | --- | --- | --- |
| `DI-<DOMAIN>-001` | <复用、一致性、隔离或恢复约束> | <为什么影响整体正确性> | <测试、代码审查或运行证据> |

## 关联模块与决策
- `<module>`：<关系>
- 长期决策：写在模块 `README.md`（本目录不设 `decisions.md`）

## 验收与任务
- 验收契约：`changes/<change-id>/ExampleMapping.md`
- active change：`changes/active/<change-id>/product.md`
- 未完成任务：`changes/active/<change-id>/TODO.md`
````

## 同步规则

1. PRD 只承载 as-built：change 归档（离开 `active/`）时由 `update-prd` 把产品事实投影进 `prd/`，在途不写。
2. discovery 把用户已确认输入交给 `product-spec` 写 change 事实与 Acceptance（落 `ExampleMapping.md`）；`product-design` 据此维护 change `design.md`。
3. 实现收工、change 归档后，对应模块文档由 `update-prd` 按现状如实重写，不保留 delta。
4. 当前实现与已确认设计或 Acceptance 冲突时保留双方并返回差距，不静默覆盖。
5. 未确认的优化建议放在明确标记的 Proposal，不冒充现状 ⟵ 边界4；必要时交回 product-discovery。
