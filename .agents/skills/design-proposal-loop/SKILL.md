---
name: design-proposal-loop
description: "用户明确要求多个完整方案互相比较或反驳、且问题高风险或决策熵高时使用：「多给几个方案对比」「这个决定很重，多想几种做法」。让少量纵向完整方案独立形成、定向反驳，以结构门、真实分叉与探针证据收敛。"
---

# DESIGN_DIALOGUE

> 模式：`DESIGN_DIALOGUE`；可读 active change、正式产品材料与仓库事实。
> 写入：比较矩阵与停止原因写 active change `exploration.md` §3（分叉与淘汰），确认后的整体方案由主会话写入 `design.md`，回合收口前合并调用 `change-report` 更新 `view.html`；候选执行者不直接写共享文件（⟵ 边界2）。
> 证据：候选、模拟与推断保持假设等级，不写成正式产品事实（⟵ 边界4）。
> 确认：价值分叉由用户确认，正式产品合同由 `product-spec` 单写（⟵ 边界1、边界2）。

仅在用户显式调用或高风险产品决策需要时使用，不属于默认开发路径。用户确认后的需求在本轮冻结，范围、Guardrail、共享合同与不可逆动作仍由主会话裁决。

## 适用门

仅当至少两个纵向方案能被当前事实支持，且第二轮质疑、原型或真实探针可能改变对象、规则、旅程或决策时启动。低决策熵由主 Thread 直接设计；缺的是用户意图时停止并询问，不用更多 Agent 替用户选择。前提：active change 已存在且处于 `exploring`（Brief 本就 REQUIRED `change_id`）；没有则先请 `product-spec` 执行 `INIT_EXPLORING`。

## Brief 与首轮

主 Thread 为少量真实不同的方案建立 Exploration Brief，冻结 change/revision、candidate ID、目标、来源、硬边界、正交约束、证据规则、peer candidate IDs、eval 与两类停止条件。Brief 可以作为 Thread 输入或临时文件，不写进 change 包；用脚本校验后才创建方案 Thread。

每个方案首轮严格独立——首轮无跨方案依赖，各方案 Thread 在一条消息里并行发起。输出纵向完整方案：核心假设（承重假设显式标注）、产品对象与规则、主旅程、状态/失败/恢复、页面职责与 UI 表达、技术影响、代价与放弃项、最便宜证伪探针。首轮不读取其它方案、评分或预期结论——独立性是本 Skill 的资格门。

## 定向反驳

1. 方案作者自己压缩方案卡：核心对象、承重假设、失败条件、最便宜探针。
2. 双方首轮均 reported 后，协调者按 Brief 激活正式 peer 绑定；若当前运行环境使用一次性只读 Subagent（不支持持久 peer 通信），由主会话对称中转双方的压缩方案卡、证伪问题与探针结果，不改写原意；首轮完成前不横向交换。
3. 只交换方案卡、证伪问题和探针结果，不共享完整历史。
4. 每方可修订或坚持并写明代价；让步要引用改变判断的事实，否则仍记为分歧。
5. 探针结果对称发给双方。主 Thread 只检查、提取分叉和综合，不代写方案卡、不参加说服。

默认一轮；若新一轮仍可能产生新事实、新分叉或新探针需求可继续。对话不改变写入权、工单边界、Acceptance、产品范围或裁决权（⟵ 边界1、边界2）；STOP 只报协调者（⟵ 边界7）。

## 分层 Eval

### 1. 结构与资格

Brief 的 eval 在发单时冻结。脚本只做二值结构检查，不评内容好坏。每个方案进入比较前由协调者给出：`ELIGIBLE | REVISE | REJECTED | BLOCKED_BY_EVIDENCE`，硬门包括：不违背目标/Guardrail/安全；核心任务闭环；对象、规则、IA 与页面职责一致；成功、失败和至少一个恢复路径；证据等级分开；技术前提诚实；最弱假设与探针明确；可转成 Acceptance。

### 2. 分叉真实性

主 Thread或一个只读 Critic 只输出 `divergence_real: true|false + reason`，检查方案是否至少在核心对象、业务规则、反馈机制、旅程、页面职责或状态模型之一真正不同。Critic 只找共同盲点，不打分、不裁决。

### 3. 探针即评测

对最弱承重假设运行成本最低且能改变决策的探针。比较矩阵按核心用户结果、最弱假设、不可逆成本、可验证性、与现有对象一致性、未来返工记录事实/探针指针、依据强度、置信度和未检验项；禁止合成总分。被完全支配方案可淘汰，各有胜负则把真实取舍交给用户。

一轮后没有新分叉、带证据让步或新探针需求，记录零信息增益，用于以后校准是否值得开对话。

## 收敛与停止

完成前至少一个方案通过资格门；高影响 finding 已解决、降级或成为显式未知；真实分叉足够用户选择；可验证事实已做合理探针。最终写一个停止原因（缺失视为未完成）：`DOMINANT_SOLUTION`、`DECISION_READY`、`SATURATED`、`BUDGET_EXHAUSTED`、`BLOCKED_BY_EVIDENCE`、`NO_VIABLE_OPTION`。

需求经用户确认后冻结；Product/Acceptance 变化需新 revision。只有用户能选择价值分叉，只有 `product-spec` 能落正式产品事实；主会话把确认后的整体方案写入 active change `design.md`。落盘：比较矩阵与停止原因写入 `exploration.md` §3（分叉与淘汰）——被淘汰的方案压成一行原因保留，不删除；回合收口前合并调用 `change-report` 更新 `view.html`。不存在打分并决定通过的 Agent，也不存在常驻 Eval Thread。

## 机器校验

```bash
python3 .agents/skills/design-proposal-loop/scripts/proposal_tool.py validate-brief <brief.yaml>
```

脚本校验字段、eval 结构、peer 与停止原因词表，不证明方案正确。对话和探针的实际证据仍由主 Thread 审核。
