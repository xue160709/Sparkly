# Product Design Pack 契约

## 目录

1. 输出模板
2. 模式差异
3. 图示约定
4. 交接字段

## 双读者去向

Pack 的每节有两个可能去向：**给人对齐** → active change 的 `exploration.md` §6；**给实现导航** → `design.md`。模板内各节标注默认去向；「方案与取舍」「关系与案例演算」「低保真方案」是对齐的核心材料，优先落 §6。

## 输出模板

```markdown
## Product Design Pack：<模块>

### 设计状态与证据
- 模式：DESIGN_PROPOSAL | DESIGN_REVIEW | AS_BUILT_SYNC
- 状态：CURRENT | PLANNED | PROPOSAL
- 来源：<用户确认 / PRD / acceptance / code:path / Demo / 推断>
- 未知：

### 方案与取舍（AS_BUILT_SYNC 省略）→ exploration.md §6
三方并排，让放弃项和代价与推荐同等可见：

| | 推荐 | 替代 | 放弃 |
| --- | --- | --- | --- |
| 核心结果 | | | |
| 最弱承重假设 | | | |
| 代价 / 不可逆成本 | | | |

### 用户任务与情境
- 用户 / 触发 / 入口 / 期望结果 / 成功信号：

### 产品对象与规则
| 对象 | 类型 | 归属 | 生命周期 | 不变量 |
| --- | --- | --- | --- | --- |

### 现有能力与复用图
| 能力 | 代码证据 | 直接复用 / 扩展 / 独立 | 理由 |
| --- | --- | --- | --- |

### 关系与案例演算 → exploration.md §6
```mermaid
<对象关系图或典型案例；mermaid 优先，退化用 ASCII>
```

### 信息架构
- 页面/区域层级：
- 导航与跨模块入口：
- 内容归属：

### 主旅程
| 步骤 | 用户动作 | 系统反馈 | 状态变化 | 退出/恢复 |
| --- | --- | --- | --- | --- |

### 交互状态
- 默认 / 空 / 编辑 / 提交中 / 成功 / 错误 / 取消 / 撤销 / 重试 / 权限：

### 页面与组件
- 组件职责 / 操作 / 文案与 i18n / 键盘焦点 / 响应式：

### 低保真方案 → exploration.md §6
```mermaid
<mermaid 优先；退化用 ASCII 或可追溯可视化路径>
```

### 跨模块影响与验收线索
- 关联模块：
- 可观察完成条件：
- 需要用户决定：<最多 1–3 项>

### Design Invariants → design.md
| ID | 必须保持的结构结果 | 验证方式 |
| --- | --- | --- |
| `DI-<DOMAIN>-001` | <复用、一致性、隔离或恢复约束> | <测试/审查/运行证据> |

### 交接
- 建议同步 Current / Planned 候选 / 仅返回观察：
- TODO / acceptance / ADR / CONTEXT 候选：
```

## 模式差异

| 字段 | PROPOSAL | REVIEW | AS_BUILT |
| --- | --- | --- | --- |
| 当前问题 | 可选 | 必填且带证据 | 只描述事实，不评价优劣 |
| 方案比较 | 有真实取舍时 | 通常需要 | 禁止 |
| 代码证据 | 按需 | 当前行为需引用 | 必填 |
| 用户确认 | 进入正式产品状态前必须 | 进入正式产品状态前必须 | as-built 同步授权来自 product-spec |
| 输出去向 | 设计候选或已确认输入 | 设计候选或已确认输入 | Current Design 证据与同步建议 |

## 图示约定

- 对象关系优先 Mermaid class/flow 或 ASCII，不用生成图替代字段定义。
- 用户旅程节点必须包含动作或系统反馈，不只列页面名。
- 状态图至少表达开始、处理中、成功、失败和取消/恢复（如适用）。
- 线框图标出信息层级和操作位置，不追求装饰性高保真。
- 涉及用户可见界面变化时默认产出 change 目录 `mockup.html`（基线阶梯与形态见 `mockup-guide.md`）；线框图不替代 mockup 的状态穷举与区块标注。
- ImageGen 结果必须标“视觉概念，非交互契约”。

## 交接字段

交给 `product-discovery`：推荐方案、替代方案、用户决策、范围与 Acceptance 候选。

交给 `product-spec`：用户已确认的产品输入、代码证据、与已确认范围或 Acceptance 的不一致。active change `design.md` 可由 `product-design` 维护；未确认观察保持 Proposal ⟵ 边界4。PRD 的 as-built 投影归 `update-prd`，在 change 归档时同步。

交给 `project-work`：确认后的设计、现有能力复用图、Design Invariants 与 Acceptance 指针；不提供文件 allowlist。
