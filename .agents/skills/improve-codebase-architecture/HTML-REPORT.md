# HTML 报告格式

架构评审渲染为 OS 临时目录中的单个自包含 HTML 文件。**零外部网络依赖**——这是决策记录，断网也必须打得开：不引 CDN，样式全部内联 `<style>`，图全部用手工 div 与 inline SVG（依赖/调用流也用 SVG 画，不再引 Mermaid 运行时；流程图源码可留在 HTML 注释里备重生成）。

通用的汇报原则（受众、语气骨架、结论先行、图示需要段落解释就重画）见 [change-report/references/report-patterns.md](../change-report/references/report-patterns.md)；本文件只保留架构评审专有的语言规则、卡片结构与图示模式。

## 脚手架

```html
<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <title>架构评审 — {{repo name}}</title>
    <style>
      /* 全部样式内联：版式基架 + 架构专有视觉。
         虚线 seam、手绘感箭头、深模块重量等 */
      body { margin:0; background:#fafaf9; color:#0f172a; font:16px/1.7 system-ui,sans-serif; }
      main { max-width:64rem; margin:0 auto; padding:3rem 1.5rem; }
      .seam { stroke-dasharray: 4 4; }
      .leak { stroke: #dc2626; }
      .deep { background: linear-gradient(135deg, #0f172a, #1e293b); }
    </style>
  </head>
  <body>
    <main>
      <header>...</header>
      <section id="candidates">...</section>
      <section id="top-recommendation">...</section>
    </main>
  </body>
</html>
```

## 语言

报告面向中文读者。**UI 标签与叙述句用中文**；[LANGUAGE.md](LANGUAGE.md) 中的架构术语（module、interface、seam 等）**保留英文原词**，不要译成「组件」「边界」等。领域概念用项目领域词汇（如 `prd/architecture.md` 或 `CONTEXT.md`，可中可英，与项目一致）。

生成时以此节为准，不要跟英文 few-shot 惯性写成整页英文。

## 页眉

仓库名、日期，以及紧凑图例：实线框 = module，虚线 = seam，红箭头 = leakage，粗深色框 = deep module。图例说明用中文（例如「实线框 = module」「虚线 = seam」）。无引言段落 —— 直接进入候选。

## 候选卡片

图示承担主要信息。正文 sparse、plain，自然使用术语表词汇（[LANGUAGE.md](LANGUAGE.md)）。

每个候选一个 `<article>`。卡片内 **可见标签用中文**：

- **标题** —— 简短中文，点明 deepening（例如「合并 Order intake 流水线」）。
- **徽章行** —— 推荐强度显示为中文：`强烈推荐`（emerald）/ `值得探索`（amber）/ `尚属推测`（slate）；依赖类别可保留英文短标签（`in-process`、`local-substitutable`、`ports & adapters`、`mock`）。
- **涉及文件** —— 等宽小字号列表（monospace）。
- **重构前 / 重构后** —— 核心。两列并排。见下方模式。图内列标题用「重构前」「重构后」。
- **问题** —— 一句中文。痛点。
- **方案** —— 一句中文。变化。
- **收益** —— bullet，每条 ≤12 字（术语原词不计入字数压力）。例如「测试只打一个 interface」「Pricing 不再跨 seam 泄漏」「删掉 4 个 shallow 透传」。
- **ADR 提示**（如适用）—— amber 色调框内一行中文。

无解释性段落。若图示需要段落才能懂，重画图。

## 图示模式

选适合候选的模式。混用。不要每张图一样 —— 多样性是目的之一。

### 依赖/调用流图（workhorse）

要点是「X 调 Y 调 Z，看这一团乱」时用 inline SVG 画 flowchart：模块为 `<rect>`+`<text>`，调用为带 `marker-end` 箭头的 `<path>`，leakage 边加 `.leak`（红）、跨 seam 的边加 `.seam`（虚线）、deep module 加 `.deep`（深底）。序列往返（「before: 6 次往返；after: 1 次」）用纵向泳道 SVG。图的逻辑结构可作为 mermaid 源码留在 HTML 注释里，便于日后重生成，但页面上渲染的必须是内联 SVG，不依赖任何运行时。

### 手工框与箭头（需要精确控制重量时）

module 为带边框标签的 `<div>`。箭头为绝对定位在 relative 容器上的 inline SVG `<line>` 或 `<path>`。当「after」需要粗边框 deep module、内部 greyed-out 时用 —— 自动布局呈现不出正确重量。

### 剖面图（适合 layered shallowness）

堆叠水平带（矮条 + 粗左边框）展示调用穿过的层。Before：6 薄层各几乎无事。After：1 厚带标注合并后的职责。

### 质量图（适合「interface 与 implementation 同宽」）

每个 module 两个矩形 —— interface 表面积、implementation。Before：interface 矩形几乎与 implementation 同高（shallow）。After：interface 短、implementation 高（deep）。

### 调用图折叠

Before：函数调用树嵌套框。After：同一树折叠进一个框，原内部调用 faded 显示在内。

## 样式指引

- 偏 editorial，非 corporate dashboard。留白充足。标题可选 serif（与 stone/slate 色系搭配良好）。
- 颜色节制：一种 accent（emerald 或 indigo），红表 leakage，amber 表警告。
- 图高约 320px，before/after 并排无需滚动。
- 图内 module 标签用小号大写加宽字距 —— 应读作 schematic，非 UI。
- 无任何脚本与外部资源。报告完全静态 —— 样式内联、图为 inline SVG、无交互。

## 优先推荐节

节标题用「优先推荐」。一张较大卡片：候选名、一句中文原因、锚链到其卡片。仅此而已。

## 语气

**中文叙述 + 英文架构术语。** 句子骨架用中文；module / interface / seam 等词直接嵌入，不翻译、不加引号堆砌。简洁不是术语漂移的借口。

**精确使用：** module、interface、implementation、depth、deep、shallow、seam、adapter、leverage、locality。

**禁止替换：** component、service、unit（指 module 时）· API、signature（指 interface 时）· boundary（指 seam 时）· layer、wrapper（指 module 时）。

**符合风格的表述：**

- 「Order intake module 偏 shallow —— interface 几乎与 implementation 同宽。」
- 「Pricing 逻辑跨 seam 泄漏。」
- 「加深：一个 interface，一处可测。」
- 「两个 adapter 才撑得起 seam：生产 HTTP，测试 in-memory。」

**收益 bullet** 用术语表命名收益：*「locality：缺陷集中在一个 module」*、*「leverage：一个 interface，N 个调用方」*、*「interface 变窄；implementation 吞掉透传」*。不要写「更好维护」或「代码更干净」—— 不在术语表中，不配占位。

无 hedging、无 throat-clearing、无「值得注意的是…」。句可成 bullet 则成 bullet。bullet 可删则删。若词不在 [LANGUAGE.md](LANGUAGE.md)，先找已有词再发明新词。
