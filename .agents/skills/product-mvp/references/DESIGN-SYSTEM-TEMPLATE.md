# Design System Template

`product-mvp` 在技术底座定下后给 `design-system/DESIGN.md` 追加工程章节时读取；视觉 Token 已由 [design-system-prompt.md](design-system-prompt.md) 写好时只补其余小节，不重做。用真实决策替换占位符；无关小节写“不适用 + 原因”，不堆通用设计知识。

```markdown
# <产品名> 设计系统

## 设计取向依据
- 产品用户画像：见 `USER_PROFILE.md`（签字前见 change 的 `exploration.md` §11）
- 关键使用情境：<设备、时间、环境、能力限制>
- 适用 Guardrail：<无 | GR-xxx + 影响>
- Demo 设计比较：<无 | COMPATIBLE/PARTIAL_DIFFERENCE/CONFLICT + 用户裁决 + Demo Pack 指针>

## UI 技术栈与组件策略
- 样式：<Tailwind/CSS variables>
- 组件：<原生/Radix/shadcn + 实际组件清单>
- 交互基元：<dialog/menu/tabs/toast 等>

## 图标 Iconography
- 唯一图标库：<lucide-react 等>
- 默认尺寸：<16/20/24>
- 动作映射：<保存→save，关闭→x，删除→trash>

## 媒体与占位图
- 来源：<public/placeholders/SVG/渐变/真实资产>
- 失败回退：<具体方式>
- 可访问性：<alt/装饰图规则>

## 数据与演示内容
- 各模块：<LIVE | FIXTURE | EMPTY>
- 示例数据标识：<如何让用户知道是示例>
- 未配置态：<Key/OAuth 缺失时首屏>

## 视觉 Token
- 颜色：<背景/文本/边框/主色/成功/警告/错误>
- 字体：<family/字号/行高/字重>
- 间距与布局：<基准网格/内容宽度>
- 圆角、阴影与动效：<token 与 reduced-motion>

## 核心组件与状态
- <组件>：默认/hover/focus/disabled/loading/error
- 空态、加载态、错误态、成功反馈：<可观察表现>

## 响应式或窗口尺寸
- <断点或窗口最小/默认尺寸>
- <键盘、触控、单手或无障碍要求>
```

完成标准：`project-work` 开发首版时可以直接从本文确定栈、token、图标、素材、数据演示和所有关键状态，不需要自行补视觉决策。
