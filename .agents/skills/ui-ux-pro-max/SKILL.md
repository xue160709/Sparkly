---
name: ui-ux-pro-max
description: "已有界面需要视觉与实现层面的专业建议时使用：配色、字体、组件样式、间距布局、响应式、无障碍与性能，「不好看」「不够专业」「配色帮我调一下」。检索本地设计知识库给出可落地建议。"
---

# UI/UX Pro Max

以下 Python 示例使用 `python3`；其它平台使用环境中可用的等价 Python 入口。

当前检索引擎与数据基线同步自上游 `nextlevelbuilder/ui-ux-pro-max-skill` v2.11.0（commit `5c0946f`）；本文件与 `references/UI-RULES.md`、`references/craft-floor.md`、`references/operate-mode.md`、`references/review-rubric.md`、`references/playbooks/` 是 CodeNow 的项目化适配层，升级上游资源时保留它们。

## 定位与优先级

本 Skill 只提供按需知识检索和工程审查，不是 UI 开发门禁，也不替代项目事实源。优先级：

1. 用户本轮明确决定与 `GUARDRAILS.md`。
2. `USER_PROFILE.md` 的目标用户和关键情境。
3. 项目 `design-system/DESIGN.md` 或已确认的 Master/page override。
4. 本 Skill 的检索建议与 `references/UI-RULES.md`。

项目已有设计系统时，用本 Skill补缺口和做质量检查，不创建竞争性的第二套视觉规范。根目录 `design-system/DESIGN.md` 首建归 `product-mvp`（从零起步时），此后的修改由本 Skill 维护。

## 使用分支

| 分支 | 进入条件 | 必读 |
| --- | --- | --- |
| 新项目/新页面 | 尚无完整设计方向，需要风格、色彩、字体和布局 | 本文件工作流 + `references/UI-RULES.md` + `references/craft-floor.md`（工具/文档界面加读 `references/operate-mode.md`） |
| 存量 UI 局部调优 | 已有界面需要定向质感提升（太素/太吵/太挤/排版乱/灰蒙蒙/文案别扭/上线收口） | `references/craft-floor.md` + 对应的 1 个 `references/playbooks/<verb>.md`（严守范围边界，不顺手改周边） |
| 局部组件/图表 | 全局设计已锁定，只缺一个领域建议 | 直接做细粒度检索；只读相关规则小节；动手改 UI 前读 `references/craft-floor.md` |
| UI Review/Bug | 已有界面，需要找可访问性、响应式、反馈、性能或设计系统漂移问题 | `references/UI-RULES.md` 对应类别 + `references/review-rubric.md`（全面审计或体验诊断时） |
| 动效方向 | 需要动效强度、GSAP 模式或 reduced-motion 建议 | `references/quick-reference.md` 动效类别 + `gsap` 检索 |
| 技术栈优化 | 需要 React/React Native 等实现建议 | 栈级检索 + 项目现有工程约束 |

存量 UI 局部调优动词路由（一次只加载匹配的 1 个）：
- 放大表现力/太素 → `references/playbooks/bolder.md` · 降噪收敛/太吵 → `references/playbooks/quieter.md` · 做减法/太满 → `references/playbooks/distill.md`
- 排版字阶 → `references/playbooks/typeset.md` · 间距对齐 → `references/playbooks/layout.md` · 配色增强 → `references/playbooks/colorize.md`
- 文案与报错 → `references/playbooks/clarify.md` · 上线前全路径收口 → `references/playbooks/polish.md`

纯后端、无界面脚本、只改数据逻辑时不加载本 Skill。

## 工作流

### 1. 提取设计问题

确认产品类型、目标用户、关键使用情境、界面入口、信息密度、品牌气质、技术栈与已有设计事实源，并先判定当前页面的**界面模式（按具体界面而非整个产品判断）**：

- **`Persuade`（说服/转化）**：落地页、营销页、定价页——允许大胆构图、强记忆点与高张力色彩策略。
- **`Operate`（操作/工具）**：应用 UI、仪表盘、后台、表单、编辑器——稳定性、可扫描性与熟悉感高于表现力，加载 `references/operate-mode.md`。
- **`Read`（阅读/理解）**：文档、指南、文章、帮助中心——行宽、结构与导览优先。
- **`Experience`（沉浸/展示）**：作品集、画廊、交互展示——作品本身占首屏，界面控件退隐。

把“用户喜欢什么”与“实现必须满足什么”分开；画像标签不直接生成新功能或验收范围。

完成标准：能用一句话描述“为谁、在什么环境、以什么界面模式、完成什么动作、界面应给什么感受”，并知道哪些视觉决定已锁定。

### 2. 获取全局推荐（仅全局方向未锁定时）

```bash
python3 .agents/skills/ui-ux-pro-max/scripts/search.py \
  "<产品类型> <行业> <气质> <信息密度>" \
  --design-system -p "<项目名称>" -f markdown
```

该检索综合产品、风格、配色、字体和版式数据。输出是候选，不自动覆盖项目设计系统。比较候选与用户画像、Guardrail、产品形态后再决定。

如果项目明确采用分层 Master/page override，可持久化结果；必须把输出根目录显式指向项目根目录：

```bash
python3 .agents/skills/ui-ux-pro-max/scripts/search.py \
  "<查询>" --design-system --persist -p "<项目名称>" \
  --output-dir "<项目根目录>" [--page "<页面名>"]
```

工具默认不覆盖已有 `MASTER.md`；只有用户明确同意替换时才使用 `--force`。CodeNow 项目已有根目录 `design-system/DESIGN.md` 时，不直接持久化出第二套事实源，只把确认后的增量合并回该文件。

需要调节设计表现时，可选用 1–10 的设计参数：

```bash
python3 .agents/skills/ui-ux-pro-max/scripts/search.py \
  "<查询>" --design-system --variance <1-10> --motion <1-10> --density <1-10>
```

- `--variance`：从居中克制到大胆不对称。
- `--motion`：从细微反馈到复杂编排，并附带匹配的 GSAP 模式。
- `--density`：从宽松展示到高密度仪表盘。

已有根目录 `design-system/DESIGN.md` 时，把确认后的增量合并回该文件，不同时维护另一份完整事实源。

完成标准：风格、主辅色、字体、布局模式、动效基调和反模式都有明确选择及产品依据；没有互相竞争的设计系统文件。

### 3. 按缺口做细粒度检索

```bash
python3 .agents/skills/ui-ux-pro-max/scripts/search.py \
  "<关键词>" --domain <product|style|color|typography|landing|chart|ux|google-fonts|icons|gsap|react|web> -n <数量>
```

常用映射：

| 缺口 | domain | 查询示例 |
| --- | --- | --- |
| 产品版式 | `product` | `saas analytics content-dense` |
| 风格/深色模式 | `style` | `minimal dark accessible` |
| 配色 | `color` | `fintech trustworthy` |
| 字体 | `typography` | `professional compact` |
| 图表 | `chart` | `time series comparison` |
| UX/无障碍 | `ux` | `loading focus error accessibility` |
| 动效 | `gsap` | `scroll reveal reduced motion` |
| React 性能 | `react` | `waterfall suspense rerender` |
| App 界面 | `web` | `touch target safe area dynamic type` |

先搜最具体的缺口；同一问题最多保留少数真正不同的候选，不把搜索结果原样堆进设计文档。

完成标准：每次检索都对应一个待决策问题，结果已转成项目内可执行规则或明确不采用的理由。

### 4. 获取技术栈建议（按需）

```bash
python3 .agents/skills/ui-ux-pro-max/scripts/search.py "<实现问题>" --stack <stack>
```

先从项目文件检测技术栈；无法检测时再询问，不静默假设。栈可选值以 `scripts/search.py --help` 为准，避免在文档中维护易过时清单。建议必须适配项目现有框架、组件库和依赖策略。

完成标准：建议落到具体组件、CSS/token、状态或性能动作，不停留在“更现代、更流畅”等形容词。

### 5. 实现或评审

- **动手写/改 UI 代码前**：读取 `references/craft-floor.md`（反 AI 套路底线、浏览器默认面与模型偏置纠偏）；`Operate`/`Read` 界面加读 `references/operate-mode.md`；存量局部调优按意图只读对应的 1 个 `references/playbooks/<verb>.md`。
- **规则与专项参考**：读取 `references/UI-RULES.md` 中与当前界面相关的类别；需要查询完整上游规则标识或具体理由时再读 `references/quick-reference.md`，交付原生/移动 UI 或专业度问题根因不明时再读 `references/pro-rules.md`。
- **全面 Review / 深度诊断**：加载 `references/review-rubric.md`，按 5 维技术审计量表、认知负荷检查表（及可选 Nielsen 10 原则）产出结构化报告，先归因系统性问题再按严重度列明细。

重点顺序：可访问性与键盘 → 触控/反馈 → 响应式与布局 → 性能 → 视觉一致性 → 动效与图表。

完成标准：每个发现都有可观察证据；实现覆盖 default/hover/focus/disabled/loading/error 等相关状态；没有用装饰偏好覆盖产品或可访问性要求。

## 输出约定

设计系统输出至少包含：

- 产品与用户依据。
- UI 技术栈、组件策略和图标库。
- 颜色、字体、间距、圆角、阴影、动效 token。
- 关键界面结构与组件状态。
- 响应式/窗口/安全区规则。
- 媒体与示例数据策略。
- 无障碍与性能下界。
- 明确反模式。

评审输出按公共严重度词表 [`.agents/docs/severity-levels.md`](../../docs/severity-levels.md) 的 `P0 / P1 / P2 / P3` 排序（跨文档引用时使用稳定前缀 `UIR-NN`）；没有可执行问题时直接说明，不制造泛泛建议。

## 收尾检查

- [ ] 设计选择可追溯到产品、画像或已确认 Guardrail。
- [ ] 项目设计系统仍是唯一视觉事实源。
- [ ] 键盘、焦点、语义、对比度和 reduced-motion 已覆盖。
- [ ] 触控目标、响应式、长文本、空/错/加载态已覆盖。
- [ ] 图标、字体、颜色、间距和组件状态一致。
- [ ] 已核对 `references/craft-floor.md`（无 AI 套路反模式，浏览器默认面已接入色板）。
- [ ] 图片有尺寸/回退/alt；列表和动画没有明显性能陷阱。
- [ ] 检索结果已转成少量项目决策，没有复制整库知识。
- [ ] 搜索无结果时已换更宽关键词重试一次；仍无结果则明确使用通用规则，没有伪造数据库命中。
