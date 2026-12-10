# TESTING_CHECKLIST 模板

当项目根目录缺少 `TESTING_CHECKLIST.md`，或验证范围变化时使用。清单是**验收证据工作台**，指向 `changes/<change-id>/ExampleMapping.md` 的绿卡场景，不复制验收契约；GWT 是合同唯一事实源，执行状态写入 active change TODO 与 test-results。

## 文件位置

- 根目录：`TESTING_CHECKLIST.md`
- 截图与日志：`test-results/`

## 模板

```markdown
# <项目名> 验证清单

最后更新：YYYY-MM-DD
主框架：<Next.js / Electron / vite-web-extension>
验证范围：<AC-* 列表 / 本次 change 的 ExampleMapping.md 全量>
覆盖说明：<仅本轮范围 / 完整 MVP / 用户指定范围>

## 环境信息

| 项目 | 值 |
| --- | --- |
| 包管理器 | npm / pnpm / yarn / bun |
| 服务地址 / 输出目录 | http://localhost:3000 / dist_chrome / Electron GUI |
| 测试工具 | lint / test / typecheck / test:e2e / Playwright / Agent 浏览器 / curl/CLI smoke / 手动走查 |
| API Key 状态 | 已配置 / 未配置，仅验空态 |

## 静态验证

| 命令 | 预期 | 状态 | 备注 |
| --- | --- | --- | --- |
| npm run lint | exit 0 | ⬜ | |
| npm run test | exit 0 | ⬜ | |
| npm run typecheck / tsc --noEmit | exit 0 | ⬜ | |
| npm run build（按需） | exit 0 | ⬜ | 默认不跑；仅发布/打包/构建产物验证 |

## 功能验证（按 ExampleMapping.md 绿卡场景）

| 模块/场景 | 验证步骤 | 预期结果 | 状态 | 证据类型 | 证据 | 可回归 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| <模块>/场景:<名> | 1. ... | ... | ⬜ | static / browser-smoke / e2e-test / unit/integration / manual / skipped | `test-results/...png` | 是/否 | |

## 未覆盖项

- [ ] <ExampleMapping.md 绿卡场景> — 未覆盖原因：非本轮范围 / 缺 Key / GUI 限制 / 脚本缺失 / 需人工确认

## 失败 / 跳过 / 阻塞

- [ ] <项> — ❌/⚠️ 原因；下一步

## 证据索引

- `test-results/...png`
- `test-results/verification-summary.md`
- `test-results/console.log`
- 关键命令输出摘要：...
```

## 状态写法

| 状态 | 含义 |
| --- | --- |
| ✅ | 已通过且有证据，可同步 active change TODO `[x]` |
| ❌ | 已执行但失败，TODO 保持 `[ ]` 并记录原因 |
| ⚠️ | 跳过或半自动，TODO 保持 `[ ]` 并写条件 |
| ⬜ | 未执行 |

## 维护规则

- `changes/<change-id>/ExampleMapping.md` 里每条绿卡 `AC-*` 至少对应一行功能验证（本清单是证据，不复制契约）。
- 截图、console log、测试 / smoke 输出摘要要能追溯到具体场景。
- 清单通过不等于自动完成；最终必须把精确版本证据写入 active change `TODO.md`，`ExampleMapping.md` 保持纯合同。
- 本轮清单只代表本轮范围；未覆盖项必须列明，不能暗示全量通过。
