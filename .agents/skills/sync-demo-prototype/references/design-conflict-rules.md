# 设计系统冲突规则

## 标准路径与错名

唯一标准路径是 `design-system/DESIGN.md`。在 `design-system/` 或仓库根发现 `Design.md`、`Deisgn.md`、`design.md` 等大小写/拼写近似文件时，返回 `MISNAMED_BLOCKED`；任何 Skill 不得生成第二份设计系统。

## 比较维度

比较颜色、字体/字阶/字重/行高、间距/内容宽度/密度、圆角/边框/阴影、图标语言、组件状态和动效。只有静态材料提供足够共同维度时才给出高置信度分类。

| 分类 | 行为 |
| --- | --- |
| `COMPATIBLE` | 继续使用现有 `DESIGN.md`。 |
| `PARTIAL_DIFFERENCE` | 展示差异，默认保留现有设计系统；新 Demo 只提供结构和交互参考。 |
| `CONFLICT` | 暂停规格落盘与开发路由，请用户选择。 |
| `UNKNOWN` | 证据不足，不自动阻断；在 active change `exploration.md` / `design.md` 明确记录未知项。 |

## 冲突时的三个选择

1. 继续使用现有设计系统（默认推荐）：保留新 HTML 的结构和交互，以现有 Token 实现。
2. 采用新 HTML 的设计系统：经用户确认后由 `ui-ux-pro-max` 更新全局 `design-system/DESIGN.md`，并在 active change `TODO.md` 增加已有页面迁移任务。
3. 建立局部第二主题：仅适用于独立子品牌、后台或明确隔离区域，否则不推荐。

裁决同步到 active change 的 `design.md`、`design-system/DESIGN.md`（如适用）和 `TODO.md`。全局切换或局部多主题满足 ADR 三道门禁时记录 ADR。

用户确认后调用扫描器的 `--design-resolution KEEP_EXISTING|ADOPT_DEMO|LOCAL_THEME` 写入 manifest。裁决必须绑定当前 `demoHash` 和 `designHash`；Demo 页面/样式/图片/字体或设计系统变化后旧裁决自动失效，不得永久压制新冲突。疑似错名不能通过该参数绕过。
