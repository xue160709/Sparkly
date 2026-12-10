---
name: improve-codebase-architecture
description: "用户要求评估既有代码的结构质量时使用：「这块代码结构怎么样」「耦合太重了」「好不好测」「AI 读不懂这块」。分析模块深度、耦合接缝、可测试性与可导航性，给出可验证的加深建议。"
---

# 改进代码库架构

发现架构摩擦，并提出 **加深（deepening）机会** —— 将浅层模块重构为深层模块。目标是提升可测试性与 AI 可导航性。

## 术语表

每条建议都必须精确使用下列术语。语言一致是核心 —— 不要滑向「组件」「服务」「API」或「边界」。完整定义见 [LANGUAGE.md](LANGUAGE.md)。

- **Module（模块）** —— 任何拥有 interface 与 implementation 的东西（函数、类、包、切片）。
- **Interface（接口）** —— 调用方使用该模块必须了解的一切：类型、不变量、错误模式、顺序、配置。不只是类型签名。
- **Implementation（实现）** —— 模块内部的代码。
- **Depth（深度）** —— interface 处的杠杆：大量行为藏在小型 interface 之后。**Deep（深）** = 高杠杆。**Shallow（浅）** = interface 几乎与 implementation 一样复杂。
- **Seam（接缝）** —— interface 所在之处；可在不就地编辑的情况下改变行为的位置。（用这个词，不要用「边界」。）
- **Adapter（适配器）** —— 在 seam 处满足 interface 的具体实现。
- **Leverage（杠杆）** —— 调用方从 depth 中获得的能力。
- **Locality（局部性）** —— 维护者从 depth 中获得的好处：变更、缺陷、知识集中在一处。

关键原则（完整列表见 [LANGUAGE.md](LANGUAGE.md)）：

- **删除测试**：想象删除该模块。若复杂度消失，说明它只是透传。若复杂度分散到 N 个调用方，说明它物有所值。
- **Interface 即测试面。**
- **一个 adapter = 假想的 seam。两个 adapter = 真实的 seam。**

本 skill 受项目领域模型约束。领域语言为好的 seam 命名；ADR 记录不应在本 skill 中重新争论的决策。

**与 change 的关系（纯评审输入）**：本 Skill 只产出架构评审材料，供决策类 skill 引用进 active change 的 `exploration.md`；它自己**不建立也不修改任何 change**（⟵ 边界2）。评审结论要进入产品或重构决策时，由 `product-discovery` 或 `product-spec` 摘取并落盘。

## 流程

### 1. 探索

先阅读项目的领域词汇表，以及你将要涉及区域中的 ADR。

然后在当前环境支持时用 Agent / Explore 类工具遍历代码库；若没有可用 subagent 工具，主会话必须用 `rg`、文件阅读和局部调用图串行完成同等探索。不要机械套用启发式规则 —— 有机探索，并记录产生摩擦之处：

- 理解一个概念是否需要在小模块之间来回跳转？
- 哪些模块是 **shallow** —— interface 几乎与 implementation 一样复杂？
- 哪些纯函数仅为可测试性被抽出，但真实缺陷藏在调用方式里（缺乏 **locality**）？
- 哪些紧耦合模块在 seam 处泄漏？
- 哪些部分未测试，或难以通过当前 interface 测试？

对疑似 shallow 的模块应用 **删除测试**：删除它会集中复杂度，还是只是转移？「会集中」即是你想要的信号。

### 2. 以 HTML 报告呈现候选方案

将零副作用的自包含 HTML 预览报告写入系统临时目录（避免污染仓库 ⟵ 边界3 临时预览豁免）。从 `$TMPDIR` 解析临时目录，回退到 `/tmp`（Windows 为 `%TEMP%`），写入 `<tmpdir>/architecture-review-<timestamp>.html`，每次运行生成新文件。始终告知绝对路径；仅在本地桌面 GUI 环境可用且未被沙箱限制时调用 `open` / `xdg-open` / `start` 打开，无 GUI 或受限环境下直接输出路径即可。

报告**零外部依赖**：样式内联 `<style>`，图全部用手工 div 与 inline SVG（调用图、依赖、序列也用 SVG 画；不引 CDN）。每个候选都有 **before/after 可视化**。要视觉化。通用汇报原则见 `.agents/skills/change-report/references/report-patterns.md`。

每个候选沿用同一模板，渲染为卡片（**可见文案用中文**；架构术语保留英文，见 [HTML-REPORT.md](HTML-REPORT.md)#语言）：

- **涉及文件** —— 涉及的文件/模块
- **问题** —— 当前架构为何造成摩擦
- **方案** —— 用一句话描述将发生什么变化
- **收益** —— 从 locality、leverage 及测试如何改善角度说明
- **重构前 / 重构后** —— 并排、自定义绘制，展示 shallowness 与 deepening
- **推荐强度** —— `强烈推荐`、`值得探索`、`尚属推测` 之一，渲染为徽章

报告末尾加 **优先推荐** 一节：优先处理哪个候选及原因。

**领域用项目领域词汇（如 `prd/architecture.md` 或 `CONTEXT.md`），架构用 [LANGUAGE.md](LANGUAGE.md) 词汇。** 若项目领域词汇定义了「Order」，应说「Order intake module」—— 而非「FooBarHandler」，也非「Order service」。

**ADR 冲突**：若候选与现有 ADR 矛盾，仅在摩擦足够真实、值得重开 ADR 时才提出。在卡片中明确标注（例如警告提示框：*「与 ADR-0007 矛盾 —— 但值得重开，因为…」*）。不要列出 ADR 禁止的每一个理论重构。

完整 HTML 脚手架、图示模式、**中文报告语言规则**与样式见 [HTML-REPORT.md](HTML-REPORT.md)。

此阶段 **不要** 提出 interface 设计。文件写完后问用户：「你想深入探索哪些？」

### 3. Grilling 循环

用户选定候选后，进入 grilling 对话。与用户一起走设计树 —— 约束、依赖、加深后 module 的形态、seam 之后是什么、哪些测试能存活。

决策逐渐明确时，同步产生以下副作用：

- **加深后的 module 引入新领域概念？** 只在项目已有领域词汇表时提议同步；不存在时不为缓存代码可发现事实而新建文件。
- **对话中澄清了模糊术语？** 若项目已有领域词汇表（如 `CONTEXT.md` 或 `prd/architecture.md`），先展示增量预览，经用户确认后按对应单写规则更新（⟵ 边界1、边界2）。
- **用户以有分量的理由拒绝候选？** 可提议写进项目现有 ADR 体系；仅当未来探索者确实需要该理由以避免重复建议时提出，跳过临时性或自明理由。
- **想探索加深 module 的替代 interface？** 见 [INTERFACE-DESIGN.md](INTERFACE-DESIGN.md)。
