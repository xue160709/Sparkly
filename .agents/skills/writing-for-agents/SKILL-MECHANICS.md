# Skill 机制

本文是 [`writing-for-agents`](SKILL.md) 的 Skill 专用分支，只定义 frontmatter、调用方式和 router Skill；通用写作原则仍以主文件为准。

## 调用方式

全部 Skill 一律模型可调用：Agent 可以按触发分支自主进入，其它 Skill 可以指向它，用户仍可直接输入名称。不存在「仅用户调用」这一档，也不再用调用策略给任何 Skill 设防。

机制：

- 不设置任何关闭模型调用的开关（`policy.allow_implicit_invocation` 恒为 `true`），也不新增等价开关；
- `description` 一律面向模型，按主文件的指针规则编写；
- 每个 Skill 的 `agents/openai.yaml` 显式写 `policy.allow_implicit_invocation: true`。省略 policy 块不等于开启，那是把策略交给平台默认，会与 frontmatter 分叉。

代价是每个 `description` 都永久进入上下文，且全部 Skill 同时参与路由竞争。因此 `description` 是精确的顶层指针，**纯触发式、不写排除条款**（R-2）：模板为「触发场景（含状态前提）+ 用户口语样例 2–4 条 + 一句做什么」，压在一行内。边界不靠否定别人，靠两条纪律：① 触发条件互不重叠——任意两条的「状态前提 + 动作对象」组合不同真；② 独占口语只在目标 Skill 出现一处（grep 可机检，近义改写人审）。

写操作型 Skill（改业务代码、写 git 历史、写正式验收证据、改协作者配置或产品边界）的防线在两层：**触发句必须含用户显式要求**（「用户明确要求提交时」「用户明确划出不做的边界时」），加正文前置条件；不在调用策略里。`description` 不得只描述能力。

## 按调用方式拆分

只有出现一个能独立触发的明确引导词，或另一个 Skill 必须自动进入该能力时，才拆出新 Skill。每新增一个 `description` 都会增加常驻上下文负载并加剧路由竞争，必须由独立发现价值抵消。

多个 Skill 共用的纯参考不要拆成 Skill：放到 Skill 系统之外的普通文件，由双方显式指向。

## Router Skill

router Skill 只列出其它入口及其适用条件，给人提供一个索引。它不是调用策略的补偿手段——被路由的 Skill 本身就能被模型自动进入，router 只服务于人的记忆。它不复制被路由 Skill 的正文。

## 完成标准

- 每个 Skill 都有 `agents/openai.yaml`，且显式声明 `policy.allow_implicit_invocation: true`；
- 全部 Skill 的 `description` 为纯触发式（无「排除：」条款），触发条件互不重叠；
- 独占口语原句只出现在目标 Skill 一处；
- 写操作型 Skill 的触发句含用户显式要求，前置条件写进 `description`，不依赖调用策略设防；
- router 只承担索引，不复制被路由 Skill 的正文。
