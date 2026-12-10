# 语言（Language）

本 skill 每条建议共用的词汇。精确使用下列术语 —— 不要替换为「组件」「服务」「API」或「边界」。语言一致是全部意义所在。

## 术语

**Module（模块）**
任何拥有 interface 与 implementation 的东西。刻意与规模无关 —— 同样适用于函数、类、包或跨层切片。
_避免_：unit、component、service。

**Interface（接口）**
调用方正确使用 module 必须了解的一切。包含类型签名，也包含不变量、顺序约束、错误模式、所需配置与性能特征。
_避免_：API、signature（过窄 —— 仅指类型层表面）。

**Implementation（实现）**
module 内部 —— 其代码体。与 **Adapter** 不同：某物可以是小 adapter 配大 implementation（Postgres repo），或大 adapter 配小 implementation（in-memory fake）。话题是 seam 时用「adapter」；否则用「implementation」。

**Depth（深度）**
interface 处的杠杆 —— 调用方（或测试）每学习一单位 interface 能触达的行为量。module **deep** 当大量行为藏在小型 interface 之后。**shallow** 当 interface 几乎与 implementation 一样复杂。

**Seam（接缝）** _（来自 Michael Feathers）_
可在不就地编辑的情况下改变行为的位置。module 的 interface **所在**之处。选择 seam 放在哪本身是设计决策，与 seam 之后放什么不同。
_避免_：boundary（与 DDD 的 bounded context 过载）。

**Adapter（适配器）**
在 seam 处满足 interface 的具体事物。描述 *角色*（填哪个槽），而非 *实质*（内部是什么）。

**Leverage（杠杆）**
调用方从 depth 获得的东西。每单位 interface 学习成本对应更多能力。一次 implementation 在 N 个 call site 与 M 个测试中回报。

**Locality（局部性）**
维护者从 depth 获得的东西。变更、缺陷、知识与验证集中在一处，而非分散在调用方。修一处，处处生效。

## 原则

- **Depth 是 interface 的属性，不是 implementation 的属性。** deep module 内部可由小型、可 mock、可替换部分组成 —— 它们不属于 interface。module 可有 **internal seams**（implementation 私有、供自身测试）以及 interface 处的 **external seam**。
- **删除测试。** 想象删除 module。若复杂度消失，module 未隐藏任何东西（只是透传）。若复杂度在 N 个调用方重现，module 物有所值。
- **Interface 即测试面。** 调用方与测试穿越同一 seam。若想测试 *越过* interface，module 形状可能不对。
- **一个 adapter = 假想的 seam。两个 adapter = 真实的 seam。** 除非 seam 上确有变化，否则不要引入 seam。

## 关系

- **Module** 有且仅有一个 **Interface**（向调用方与测试呈现的表面）。
- **Depth** 是 **Module** 的属性，相对其 **Interface** 衡量。
- **Seam** 是 **Module** 的 **Interface** 所在之处。
- **Adapter** 位于 **Seam**，满足 **Interface**。
- **Depth** 为调用方产生 **Leverage**，为维护者产生 **Locality**。

## 拒绝的框架

- **Depth 作为 implementation 行数与 interface 行数之比**（Ousterhout）：奖励 padding implementation。我们改用 depth-as-leverage。
- **「Interface」仅指 TypeScript `interface` 关键字或类的 public 方法**：过窄 —— 此处 interface 包含调用方必须知道的每个事实。
- **「Boundary」**：与 DDD bounded context 过载。说 **seam** 或 **interface**。
