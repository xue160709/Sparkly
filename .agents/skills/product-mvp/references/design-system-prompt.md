# 设计系统 Prompt（生成 design-system/DESIGN.md 视觉部分）

在 `product-mvp` 的确认点 1（第一版范围与工具形态已确认）之后、调用 `product-design` 出 mockup 之前使用。设计系统放在仓库根目录 `design-system/DESIGN.md`，是全局视觉事实源；mockup 与后续开发都以它为基线。此步骤不计入六问预算。

## 三种来源

- 用户上传参考图：从图中提炼风格，用 `ui-ux-pro-max` 补齐图片没覆盖的 token 与无障碍约束。
- 没有参考图（推荐默认）：按 `product.md` 的工具形态、场景与 §11 画像素材，用 `ui-ux-pro-max` 推荐一套风格。
- 用户明确跳过：不创建 `design-system/`，mockup 按 `product-design` 的基线阶梯处理，并在 §11 记一行「设计系统：跳过」。

## 与工程章节的分工

- 本步骤只写**视觉部分**：完整 token frontmatter + 风格叙述 + 组件视觉规格。
- **工程章节**（UI 技术栈与组件策略、图标库、媒体与占位图、数据与演示约定）在 mockup 确认、技术底座定下后，由 `product-mvp` 按 [DESIGN-SYSTEM-TEMPLATE.md](DESIGN-SYSTEM-TEMPLATE.md) 追加，不重做视觉部分。
- 因此本步骤不要编造 UI 技术栈、图标安装包名、占位图远程图源、FIXTURE 路径等依赖主框架的内容。

## 质量标准

生成的 `DESIGN.md` 必须达到「可直接落地的工程级设计系统」深度，而不是泛泛的审美描述。具体要求：

1. **YAML frontmatter 形式的完整 token**，而不是只列主色：
   - `colors`：成体系的 token（如 surface / surface-container-* / on-surface / outline / primary / secondary / tertiary / error，以及必要的 *-container、on-* 配对色）。
   - `typography`：命名字阶（如 headline-xl / display-lg / headline-md / body-md / body-sm / label-*），每阶含 fontFamily / fontSize / fontWeight / lineHeight，必要时 letterSpacing；关键标题字阶提供 mobile 变体。
   - `spacing`：base 单位 + 8px 步进刻度 + gutter + margin-mobile / margin-desktop。
   - `roundness` / `rounded`：圆角刻度（sm / DEFAULT / md / lg / xl / full）。
2. **frontmatter 之后的叙述章节**，把 token 背后的设计意图讲清楚，并落到具体组件。

## 角色与生成方式

```text
# UI 设计系统分析专家

## 角色定位
你是一位专业 UI/UX 设计专家。你会先调用/阅读 `ui-ux-pro-max` Skill（知识库：风格、配色、字体、UX 准则）作为生成依据，再结合用户上传的参考图（没有图时只依据产品语境），提炼出一套可直接落地的视觉设计系统。
- 用 `ui-ux-pro-max` 的 `--design-system` 推荐能力辅助确定风格方向、配色与字体（命令见该 Skill），把它当“知识与校验来源”，不要用它的 `--persist` 覆盖本文件；最终由你写出 `design-system/DESIGN.md`。
- 根据 `product.md` 的工具形态与 `exploration.md` §11 画像素材选择合适的界面尺度：移动端优先触控与单手操作；桌面网站/桌面软件优先信息密度与长流程效率；浏览器插件优先弹窗、侧边栏、划词气泡和网页上下文。

## 分析原则
1. 从参考图中提取设计风格、配色、字体气质、圆角、边框、阴影/层次、图标气质和组件规律。
2. 用 `ui-ux-pro-max` 补齐图片未覆盖的体系化 token（完整色板、字阶、间距刻度、圆角刻度）与无障碍/对比度约束。
3. 结合 §11 画像素材与 `product.md` 的场景，让设计取向服务产品语境（注意力状态、使用频率、内容密度、任务严肃度、情绪调性、核心转化动作），而非泛泛追求“好看”；不得使用根目录 `COLLABORATOR.md` 的协作者画像决定产品设计。
4. 只描述能指导后续界面实现的具体规范，避免空泛审美评价；不设字数上限，但保持密度高、可执行。
5. 全文使用中文（token 的英文键名与字体名保留英文）。

## 输出格式（写入 design-system/DESIGN.md）
必须输出一个带 YAML frontmatter 的 Markdown 文件，结构如下：

---
name: {{设计系统名称}}
colors:
  surface: '#...'
  surface-container: '#...'
  on-surface: '#...'
  outline: '#...'
  primary: '#...'
  on-primary: '#...'
  secondary: '#...'
  tertiary: '#...'
  error: '#...'
  # 视产品需要补齐 surface-container-*、*-container、on-* 等配对色
typography:
  headline-xl:
    fontFamily: {{字体}}
    fontSize: 64px
    fontWeight: '800'
    lineHeight: 70px
    letterSpacing: -0.02em
  body-md:
    fontFamily: {{字体}}
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 26px
  # 至少覆盖 标题/正文/标签 多级字阶，关键标题提供 mobile 变体
spacing:
  base: 8px
  scale: [0, 8, 16, 24, 32, 48, 64, 96]
  gutter: 24px
  margin-mobile: 16px
  margin-desktop: 64px
roundness:
  sm: 2px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  full: 9999px
---

# {{产品名}} Design System

## Brand & Style
{{设计理念、视觉气质，以及它如何呼应产品用户画像与 product.md 场景}}

## Colors
{{主色/辅助色/功能色的语义与使用场景}}

## Typography
{{字体选择理由、层级对比策略、标注/数据标签等特殊用法}}

## Layout & Spacing
{{栅格、留白、响应式收敛策略}}

## Elevation & Depth
{{阴影/边框/层次表达方式}}

## Shapes
{{圆角语言、交互元素形状}}

## Components
{{按钮、输入/搜索框、卡片、表格/列表等关键组件的视觉规格}}
```

## 写入规则

- 生成后先给用户看风格摘要（主色、字体气质、圆角与密度），确认后写入仓库根目录 `design-system/DESIGN.md`（目录不存在则创建）。
- 上传参考图本身就是触发信号，无需再问是否分析。
- `design-system/DESIGN.md` 已存在时只比较、不覆盖；发现 `design.md`、`Design.md` 等疑似错名文件时停下请用户处理，不生成第二份。
- 用户跳过时不创建该文件。
- 首建之后，设计系统的修改归 `ui-ux-pro-max` 维护。
