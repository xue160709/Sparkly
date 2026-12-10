---
name: change-report
description: "决策或实现类 skill 更新 change 文件后的回合收口时，或用户说「看看进展」「汇报一下」「现在到哪了」时使用。作为 view.html 的唯一撰写者输出面向决策者的精炼汇报页并自检。"
---

# Change Report：汇报页单写者

> 模式：`REPORT`；可读 change 目录全部文件与其引用的正式 PRD/Acceptance。
> 写入：只写 `changes/active/<id>/view.html`，任何阶段都是它的唯一撰写者（⟵ 边界2）；不写其余任何文件。
> 证据：只转述已落盘内容；页面出现的 `Q-*` 在 `product.md` 中存在，`AC-*` 在 `ExampleMapping.md` 或 `product.md` 中存在（`scripts/check_view.py` 复检）。
> 确认：本 Skill 不做取舍决策，只做汇报取舍；方案内容以 `product.md` / `design.md` / `exploration.md` 为准。

## 定位

`view.html` 是 change 的当前汇报态，**受众是老板**：精炼、突出重点、说清楚。写入内容的 skill 视角是「把我这轮的产出放进去」，本 Skill 的视角是「老板此刻需要决定什么」——所以撰写权收在一支笔，其余 skill 写完 markdown 后在本轮收口前合并调用本 Skill，而不是各自改页面或每步重复重绘。

模板产不出为具体方案定制的图，所以页面由模型撰写；一致性靠单写者与 [references/report-patterns.md](references/report-patterns.md) 的公约，事实一致性靠 `scripts/check_view.py`。

## 进入

- 本轮对话中有 skill 更新过 change 内容文件（`exploration.md` / `product.md` / `design.md` / `TODO.md` / `ExampleMapping.md` / `PainPoints.md`），在向用户收口前合并刷新一次；
- `product-spec` 执行 `INIT_EXPLORING` 建立 change 时，生成初版；
- 用户直接要求刷新或重建汇报页。

## 撰写流程

1. 读 `product.md`（frontmatter 的 `status` / `revision` / `aligned_at` 与正文）、本轮刚写入的那个文件、以及上一版 `view.html`；其余 change 文件按第 2 步缺什么补读什么。只有重建初版、上一版 `view.html` 缺失或用户要求重建时才通读整个目录。
2. 按 [report-patterns.md](references/report-patterns.md) 的阶段矩阵确定五问在当前阶段的答案形态；首节永远是「需要你决定什么」。
3. 取舍：只保留改变决定所需的内容。过程、原始素材、文件级 diff、AI 内部状态一律不进；淘汰方案只留一行「考虑过、为何排除」。
4. 撰写或改写页面：机器可读事实写入 `<meta>`（见公约）；业务逻辑优先用图示模式库中的模式，不写大段文字。
5. 自检：运行 `scripts/check_view.py <change-dir>`，五项全过才算完成；失败则修复后重跑。

## 停止条件

- `product.md` 不存在或 frontmatter 缺 `status`/`revision`：停止，请 `product-spec` 先补容器。
- 内容文件之间存在未解决的矛盾（如 `design.md` 与 `product.md` 对同一规则各执一词）：如实汇报为「待你决定」项，不擅自裁决。
- 本 Skill 不修改 markdown：发现内容错误时报给对应写入者，不顺手改。
