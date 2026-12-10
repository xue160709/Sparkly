# Next.js 验证参考

仅在 `TODO.md` 主框架为 **Next.js** 时读取。

## 前置

1. 读 `selector-and-testid.md`，确认本轮验收路径触及的交互元素有语义选择器或稳定 `data-testid`。
2. 读 `browser-playwright.md`，优先使用项目本地 Playwright / E2E 入口；没有时再准备一次性浏览器 smoke 与 `test-results/`。
3. 启动实际 dev 或 preview 服务，记录端口。

## 静态验证

按项目 scripts 跑：

- `lint`
- `test`
- 类型检查（若有）

`build` 默认不跑；仅在用户要求、发布/部署前或 TODO 明确要求验证构建产物时按需执行。`lint` / `test` / 类型检查失败时，UI 项和相关非 UI 项不得打勾；先记录阻塞或交给开发 Skill 修复。

## 动态验证

推荐流程：

```bash
npx playwright test        # 若项目已有 e2e 配置
playwright-cli open http://localhost:3000 --persistent   # 可选探索型工具
playwright-cli snapshot
playwright-cli screenshot --filename=test-results/nextjs-initial.png
```

登录/会话类流程：

```bash
playwright-cli fill "data-testid=login-input-email" "test@example.com"
playwright-cli fill "data-testid=login-input-password" "password"
playwright-cli click "data-testid=login-btn-submit"
playwright-cli goto http://localhost:3000/dashboard
```

若元素缺失：

1. 先 `snapshot` 或 Python Playwright 侦察。
2. 确认是 testid 缺失还是 UI 未渲染。
3. testid 缺失可补最小 testid 后复验；UI bug 则记录失败。

## API / Route Handler

- 关键 Route Handler 可用 `curl` 直接测状态、错误态和响应结构。
- 无 API Key 时，只验未配置提示、错误态、空态；真实远程调用标跳过。
- console / 服务端日志不得包含 Key、Token、用户隐私原文。
- App Router 验证时特别检查 server/client boundary：客户端组件不得直接读取服务端密钥；Route Handler / Server Action 的错误态要能被 UI 呈现。
- 数据缓存、revalidate、query key 或 optimistic state 会影响用户可见结果时，应在浏览器证据中说明刷新前后状态。

## TODO 回写建议

- `lint/test/typecheck` 通过只能勾 §8 或静态验证项。
- 涉及 UI 用户流程的 `AC-*` 必须有浏览器证据或明确半自动证据。
- 缺稳定选择器导致无法机器验收时，对应 `TODO.md` 验收项不打勾；补 selector / testid 任务写回 active change `TODO.md`「新发现」节。
- 若主流程已稳定通过但只保留截图，建议新增正式 Playwright 测试作为后续回归资产。
