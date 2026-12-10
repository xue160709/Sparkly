# 公共证据词表

全仓证据等级只有这一套定义。各 skill 的本地词表是**映射引用**，不再自持定义；新增词表先并入此处再使用。

## 证据类别（E1–E5）

| 类别 | 含义 | 可支持的结论 |
| --- | --- | --- |
| `E1` 真实用户证据 | 访谈、真实用户可用性观察、反馈原文、可靠行为数据 | 描述该样本或数据中实际出现的问题与模式 |
| `E2` 产品与项目事实 | Explorer Thread 对真实应用的运行观察、已确认画像、PRD、Guardrail、代码可见行为 | 描述当前目标、约束与系统现状 |
| `E3` 合理推断 | 从 E1/E2 推导但尚未被用户确认 | 问题解释、用户需要、待验证假设 |
| `E4` 模拟体验 | AI 依据画像与情境生成的心声、情绪与建议 | 发现盲点与研究问题；不能证明真实感受或发生率 |
| `E5` 体验机会 | AI 的机会方向或设计输入，本身不是证据 | 交后续设计与范围决策比较 |

E5 是产物类型而非更高等级；重复的 E4 不会升级。

## 验证状态

| 状态 | 含义 |
| --- | --- |
| `REPRODUCED` | 已在声明的环境中按步骤实际复现 |
| `OBSERVED` | 实际看到该行为，但尚未独立复走 |
| `STATIC` | 只从 PRD、代码、截图或静态材料发现 |
| `INFERRED` | 从已知事实推断，尚未观察 |
| `UNTESTED` | 缺运行环境、权限、数据、设备或安全条件，未测试 |

`interaction-flow-review` 的 evidence（`STATIC/RUNTIME/INFERRED`）映射：`RUNTIME` = 实际运行观察，等价 `OBSERVED` 或 `REPRODUCED`（按是否复走区分）；`STATIC`、`INFERRED` 同名同义。其 verification（`REPRODUCED/NOT_REPRODUCED/UNTESTED`）中 `NOT_REPRODUCED` = 按步骤尝试但未复现，介于 `OBSERVED` 与 `UNTESTED` 之间，保留原词。

## 与 confirmation_source 的映射（哪些能进合同）

正式产品事实（PRD、Acceptance、Current/Planned）由 `product-spec` 按 `confirmation_source` 写入。证据等级到确认来源的换算：

| 证据 | 可映射为 | 能否进合同 |
| --- | --- | --- |
| 用户在对话或 view.html 上的明确选择 | `explicit_user_statement` | ✅ |
| `E2` + `REPRODUCED`/`OBSERVED`（真实运行观察） | `verified_as_built` / `confirmed_artifact` | ✅（限当前事实，不产生新计划） |
| `E1` 真实用户证据 | `external_evidence` | ✅（限描述该样本的事实） |
| `E3` 合理推断、任何 `INFERRED` | `agent_proposal` | ❌ 候选，须经用户确认升级 |
| `E4` 模拟体验、`E5` 机会、`STATIC` 独证、`UNTESTED` | `agent_proposal` / `unknown` | ❌ |

一句话规则：**`INFERRED` 与模拟产物不进合同**；它们只能作为候选落 `exploration.md`，经用户确认后以 `explicit_user_statement` 身份由单写者落盘。
