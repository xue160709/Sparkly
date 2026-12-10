# 非 UI 代码验收参考

用于纯函数、数据转换、API Route / 服务封装、Electron IPC、浏览器插件 background、CLI / 脚本等无法用 `data-testid` 直接点击的代码。

## 原则

- 非 UI 验收也必须可复现、可观察、可回写 TODO。
- 非 UI 验收不能只靠代码阅读；必须有测试、smoke、curl、fixture、日志摘要或明确人工步骤之一。
- 优先级：已有单测/集成测试 > 新增最小测试 > smoke 脚本 > curl/CLI > 日志证据 > 人工步骤。
- 外部 API 默认不依赖真实 Key：先验未配置态、错误态、mock 成功态和日志脱敏；真实远程调用只在 Key 和网络条件明确可用时执行。
- 不输出 API Key、Token、用户隐私原文；日志和测试快照只保留摘要。

## 验收方式映射

| 代码类型 | 推荐证据 |
| --- | --- |
| 纯函数 / 工具函数 | 单元测试：输入 fixture，断言输出与边界情况 |
| 数据转换 / 校验 | fixture JSON + 单测，覆盖空值、非法值、极值 |
| API Route / 服务封装 | mock fetch / mock SDK 的集成测试；无 Key 时测未配置态 |
| Electron IPC / preload | handler 单测或 smoke，断言参数摘要、返回结构和错误分支 |
| 浏览器插件 background | message handler / storage 读写测试；必要时 mock `chrome.storage` |
| CLI / 脚本 | 执行命令，记录 exit code、stdout 摘要和错误态 |
| 第三方服务降级 | mock 超时、失败响应、空响应，断言 fallback 和日志 |
| LLM / AI 生成接口 | Key 缺失、请求封装、超时/错误、返回结构变化、降级与脱敏日志；真实生成可跳过 |
| storage / 本地持久化 | localStorage / chrome.storage / 文件读写的成功、失败、权限拒绝和迁移路径 |

## API / LLM 专项

涉及模型、AI、远程 API 时，不要求在无 Key 环境里证明真实生成成功，但必须验证：

- Key 缺失或未配置时，UI/API 返回可理解错误，不泄露内部堆栈。
- 请求封装使用正确 base URL、method、headers 和参数摘要；日志只记录长度、枚举值、状态码、耗时。
- 第三方超时、401/403/429/500、空响应、结构变化时，有错误提示或降级路径。
- mock 成功态能覆盖前端/调用方对响应结构的读取。
- TODO 中真实远程调用项在无 Key 时保持 `[ ]` 或标 `⚠️ 跳过`，不得打勾。

## 平台与存储专项

| 场景 | 验收要点 |
| --- | --- |
| Electron IPC | channel 名、参数摘要、main/preload/renderer 边界、成功/失败返回结构 |
| 插件 background | message 类型、sender 限制、service worker 生命周期、远程请求失败态 |
| localStorage | key 命名、读写成功、JSON parse 失败、清除/重置 |
| chrome.storage | 权限、读写回调/Promise、配额或失败分支 |
| 文件/剪贴板 | 权限拒绝、路径/内容摘要、失败提示 |

## 必跑命令

按项目实际 scripts 执行：

```bash
npm run lint
npm run test
npm run typecheck
```

若没有 `typecheck`，可用项目本地 TypeScript：

```bash
npx tsc --noEmit
```

若某个 script 不存在：记录 `⚠️ 未提供该 script`，不要伪造通过；同时在 TODO 追加“补齐测试脚本 / 类型检查脚本”的后续项。

临时 debug / smoke 脚本如果能稳定复现核心路径，应整理为正式测试并纳入项目脚本；否则在 `test-results/verification-summary.md` 中标注为一次性证据。

## 证据写法

```markdown
### 非 UI 验收
| 模块 | 验收方式 | 结果 | 证据 |
| --- | --- | --- | --- |
| lib/normalize.ts | npm run test -- normalize | ✅ | 12 tests passed；可回归 |
| app/api/generate | mock API Key 缺失态 | ✅ | 返回 400 + 脱敏错误日志；可回归 |
| app/api/generate | 无真实 Key 远程生成 | ⚠️ | 跳过真实生成；用户本地配置 Key 后复验 |
```

## 失败处理

- 测试失败：TODO 对应项保持 `[ ]`，写明失败用例和下一步。
- 无测试入口：TODO 对应项保持 `[ ]` 或标部分完成，补“增加测试入口”任务。
- 只能人工确认：写 `⚠️ 跳过` 和用户本地验证步骤，不得直接打勾。
