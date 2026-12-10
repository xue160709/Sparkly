# 稳定选择器与 data-testid 规范

用于可机器验收的 Web UI：Next.js 页面、Electron renderer、插件 popup/options/side panel/new tab。

## 原则

- 稳定选择器服务于 `changes/<change-id>/ExampleMapping.md` 的绿卡验收场景路径，是 Playwright 与自动化验收操作 UI 的“机器接口”；实际使用的 selector 记录在 active change TODO 或 test-results 证据中，不写进 GWT 正文。
- 首选语义选择器：`role`、`label`、accessible name、稳定标题或表单关联；语义选择器不稳定或不唯一时，再使用 `data-testid`。
- `data-testid` 不表达样式、布局、文案或视觉位置，不依赖 CSS hash、DOM 顺序或中英文文案。
- testid 在同一页面/入口内必须唯一；跨页面可复用同一业务语义，但不要让一个页面内出现多个相同 testid。
- UI 文案、颜色、布局调整不应导致 testid 改名；只有业务语义变化时才改。

## 覆盖范围

必须具备稳定选择器（语义选择器或 `data-testid`）：

- 绿卡场景（主流程与异常）会点击、填写、选择或断言的元素。
- 核心业务按钮：提交、保存、删除、复制、上传、刷新、生成、登录、授权等。
- 重复列表项、动态渲染区域、图标按钮、菜单项、Tab、对话框、抽屉、折叠面板。
- 多语言/文案易变界面、纯图标控件、多个同名按钮或 role/text 无法唯一定位的元素。

非交互但需要断言时，可给关键状态容器加 testid，例如错误提示、结果列表、空态。

不建议加 testid：

- 纯布局 `div`、样式包装层、装饰容器。
- 不在绿卡验收场景路径上的一次性展示元素。
- 已有稳定 label/role 且不会被多语言或重复结构影响的简单表单控件。
- 视觉位置或样式命名的元素，例如 `left-card`、`blue-button`、`big-title`。

## 命名规则

```text
{页面或区域}-{元素类型}-{动作或语义}
```

常用元素类型：

| 类型 | 缩写 |
| --- | --- |
| button | `btn` |
| link | `link` |
| input | `input` |
| select | `select` |
| tab | `tab` |
| dialog | `dialog` |
| menu item | `menuitem` |
| status / message | `status` |
| list / item | `list` / `item` |

示例：

| 元素 | testid |
| --- | --- |
| 登录提交按钮 | `login-btn-submit` |
| 邮箱输入框 | `login-input-email` |
| 登出按钮 | `layout-btn-logout` |
| 结果列表 | `generate-list-results` |
| 错误提示 | `generate-status-error` |
| 插件 options 保存 Key | `options-btn-save-key` |

不推荐：

| 问题 | 不推荐 | 推荐 |
| --- | --- | --- |
| 视觉命名 | `blue-button` | `login-btn-submit` |
| 顺序命名 | `button-1` | `history-btn-delete` |
| 位置命名 | `left-panel-card` | `dashboard-list-projects` |
| 文案绑定 | `btn-开始生成` | `generate-btn-submit` |

## 代码示例

```tsx
<button data-testid="login-btn-submit" onClick={handleSubmit}>
  登录
</button>

<input
  data-testid="login-input-email"
  type="email"
  value={email}
  onChange={(event) => setEmail(event.target.value)}
/>
```

## 验收步骤写法

TODO 或 `TESTING_CHECKLIST.md` 中建议写成：

```markdown
1. 打开 `/login`
2. 填写 `role=textbox[name=邮箱]` 或 `data-testid=login-input-email`
3. 填写 `role=textbox[name=密码]` 或 `data-testid=login-input-password`
4. 点击 `role=button[name=登录]` 或 `data-testid=login-btn-submit`
5. 预期跳转首页，并出现 `data-testid=layout-btn-logout`
```

## 缺失时怎么处理

- 开发阶段：由 `project-work` 为本轮验收路径触及的元素补齐。
- 验收阶段：若缺稳定 selector 但可用 role/text 临时稳定定位，可先记录“临时定位”；同时把补 selector / testid 写回 TODO 后续项。
- 不得因缺稳定 selector 就无证据打勾。
