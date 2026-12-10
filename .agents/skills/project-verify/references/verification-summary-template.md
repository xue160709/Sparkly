# 验收交接摘要模板

用于 `test-results/verification-summary.md`。目标是让下一轮执行者快速知道本轮验了什么、哪些证据可靠、哪些还不能打勾。

```markdown
# Verification Summary

日期：YYYY-MM-DD
执行者：<Agent / 人>
验证类别：正式验收（project-verify）
验证范围：<AC-* 列表 / 本次 change 的 ExampleMapping.md 全量 / 用户指定范围>
主框架：<Next.js / Electron / vite-web-extension / 其他>

## 结论

| 状态 | 数量 | 说明 |
| --- | --- | --- |
| 通过 | 0 | |
| 失败 | 0 | |
| 跳过 | 0 | |
| 阻塞 | 0 | |

## 命令证据

| 命令 | 结果 | 摘要 |
| --- | --- | --- |
| npm run lint | ✅/❌/⚠️ | |
| npm run test | ✅/❌/⚠️ | |
| npm run typecheck / tsc --noEmit | ✅/❌/⚠️ | |
| npm run build（按需） | ✅/❌/⚠️ | 触发原因： |

## 功能证据（按 ExampleMapping.md 绿卡场景）

| 模块/场景 | 证据类型 | 结果 | 证据路径 / 摘要 | 可回归 |
| --- | --- | --- | --- | --- |
| <模块>/场景:<名> | static / browser-smoke / e2e-test / unit/integration / manual / skipped | ✅/❌/⚠️ | `test-results/...` | 是/否 |

## 失败 / 跳过 / 阻塞

- <模块/场景>：<原因>；下一步：<交给 project-debug / 用户本地确认>

## TODO 回写

- 已回写：<位置>
- 未回写：<原因>

## 后续建议

- <是否需要把 browser-smoke 沉淀为 Playwright 回归测试>
- <是否需要补 selector / data-testid>
- <是否需要用户提供 API Key / GUI 环境 / Chrome 加载确认>
```
