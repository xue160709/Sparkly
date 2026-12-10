---
name: change
description: "用户显式输入 change 口令时的兼容路由入口：转发并完整执行 product-spec 的合同。"
---

# Change 兼容入口

这是稳定入口，不是第二套 change 工作流。

收到显式 `change` 调用后，完整读取并执行 `../product-spec/SKILL.md`。所有创建、选择、恢复、revision、状态、Product、Acceptance、Design/TODO 交接、验证证据和归档规则都以 `product-spec` 为唯一事实源。

本入口不得复制模板、另建状态机、拆分代码 writer、生成文件 allowlist，或用自己的规则覆盖 `product-spec`。若本文件与 `product-spec` 冲突，以 `product-spec` 为准并修正本入口。
