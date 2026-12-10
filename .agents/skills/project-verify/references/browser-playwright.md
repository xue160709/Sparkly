# 浏览器自动化与 Playwright 参考

用于 Web UI 动态验证、截图取证、console/network 排查。Next.js、Electron renderer、插件 popup/options 静态预览都可复用。

## 两类浏览器验证

| 类型 | 作用 | 产物 | 是否长期回归 |
| --- | --- | --- | --- |
| 探索型验证 | Agent 临时打开页面、点击、截图、看 console/network，证明本轮现象 | `test-results/*.png`、console/network 摘要 | 否 |
| 回归型测试 | 写入项目的 Playwright / E2E 测试，可重复运行 | `tests/e2e/*`、`npm run test:e2e` | 是 |

核心主流程如果多次依赖探索型验证，应在 TODO 后续项建议沉淀为回归型 Playwright 测试。

## 工具选择

| 场景 | 优先工具 |
| --- | --- |
| 项目已有 E2E 入口 | `npm run test:e2e` / `npx playwright test` / 项目本地 `@playwright/test` |
| 少量点击、填表、截图、保持登录态 | `npx playwright` / `playwright-cli` / Agent 自带浏览器 |
| 连续操作、批量截图、捕获交互期间 console、侦察 DOM | Python Playwright / `@playwright/test` |
| 当前运行表面提供浏览器能力 | 使用可用工具，但按本文证据格式落地 |
| 服务没启动或端口不明 | 先启动服务并确认 URL，再自动化 |

## 工具准备优先级

先检查项目本地能力，不要默认全局安装：

```bash
npm run | sed -n '/test:e2e/p'
npx playwright --version
```

若项目已有 `test:e2e` 或 Playwright 配置，优先运行项目脚本；这类证据可标为 `e2e-test`。

## 复用已装浏览器（默认优先，避免每次下载）

**不要每轮都 `npx playwright install`**。优先复用机器上已有的浏览器，按下面顺序选第一个可用的：

1. **复用 ms-playwright 缓存里已装的完整 chromium（推荐）**：默认 `launch()` 用的是轻量 `chrome-headless-shell`，缺它就会触发下载；但只要缓存里有**完整** `chromium-<rev>`，用 `channel: 'chromium'` 跑新版 headless 即可，**零下载**。
   - 检查缓存：macOS `~/Library/Caches/ms-playwright/`、Linux `~/.cache/ms-playwright/`、Windows `%USERPROFILE%\AppData\Local\ms-playwright`。
   - JS：`chromium.launch({ channel: 'chromium', headless: true })`
   - Python：`p.chromium.launch(channel="chromium", headless=True)`
2. **复用系统已装的 Google Chrome / Edge（完全不依赖 ms-playwright 缓存）**：`channel: 'chrome'` 或 `'msedge'`。本地有 Chrome 且不想攒 ms-playwright 缓存时最省。
3. **指定已有旧 build 的 `executablePath`（版本兜底）**：缓存只有旧 build（如 `chromium-1223`）又不想拉新 build 时，`launch({ executablePath: '<.../chromium-1223/.../Google Chrome for Testing>' })`。注意 build 与已装 Playwright 期望版本不一致时 CDP 多半兼容但不保证，优先方案 1/2。
4. **实在缺再装，且只装需要的**：`npx playwright install chromium`（完整 + headless-shell）或只补 `npx playwright install chromium-headless-shell`。装一次进**全局缓存**，后续各项目 / 各并行 worker 复用，不必重复装。

> 浏览器缓存默认就是**用户级全局共享**（跨项目复用同一份）。除非要自定义路径，不用设 `PLAYWRIGHT_BROWSERS_PATH`。判断「期望哪个 build」：看 `node_modules/playwright-core/browsers.json` 的 `revision`，与缓存目录名对比。

没有项目级 E2E 时，可用 `npx` 做一次性探索：

```bash
npx --yes playwright --version
mkdir -p test-results
```

`playwright-cli` 是可选工具，只有当前环境已安装或项目明确使用它时才优先：

```bash
if command -v playwright-cli >/dev/null 2>&1; then
  playwright-cli --version
fi
mkdir -p test-results
```

全局安装因权限、沙箱或网络失败时，不要重复空转。该会话统一降级为项目本地 Playwright、`npx --yes playwright`、Agent 自带浏览器、curl/server log 或人工步骤；UI 项不得无证据打勾。

## playwright-cli 可选准备

仅在项目或当前环境明确使用 `playwright-cli` 时执行：

```bash
if command -v playwright-cli >/dev/null 2>&1; then
  playwright-cli --version
else
  echo "playwright-cli not found; use project Playwright, npx playwright, Agent browser, or manual fallback"
fi

mkdir -p test-results
```

若仍不可用，在 `TESTING_CHECKLIST.md` / `TODO.md` 验证记录中标 `⚠️ 阻塞`；UI 项不得打勾。

## 常用命令

```bash
playwright-cli open http://localhost:3000 --persistent
playwright-cli goto http://localhost:3000/dashboard
playwright-cli fill "data-testid=login-input-email" "test@example.com"
playwright-cli click "data-testid=login-btn-submit"
playwright-cli screenshot --filename=test-results/login-success.png
playwright-cli snapshot
playwright-cli console
playwright-cli network
playwright-cli close
```

项目本地 Playwright 示例：

```bash
npx playwright test
npx playwright test tests/e2e/login.spec.ts
npx playwright show-report
```

保持登录态：第一次用 `open --persistent`，后续页面跳转用 `goto`。

## 先侦察再操作

动态应用不要刚 `goto` 就查 DOM。先等待渲染完成，再截图或读取元素：

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    # 复用已装完整 chromium，避免下载 headless-shell；缺完整 chromium 时去掉 channel
    browser = p.chromium.launch(headless=True, channel="chromium")
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto("http://localhost:3000")
    page.wait_for_load_state("networkidle")
    page.screenshot(path="test-results/home-inspect.png", full_page=True)
    print(page.locator("button").count())
    browser.close()
```

## 捕获 console 日志

交互期间的日志比操作后单次 `console` 更完整：

```python
from playwright.sync_api import sync_playwright

logs = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, channel="chromium")
    page = browser.new_page(viewport={"width": 1440, "height": 900})

    def on_console(msg):
        line = f"[{msg.type}] {msg.text}"
        logs.append(line)
        print(line)

    page.on("console", on_console)
    page.goto("http://localhost:3000")
    page.wait_for_load_state("networkidle")
    page.click("text=Dashboard")
    page.wait_for_timeout(1000)
    browser.close()

with open("test-results/console.log", "w") as f:
    f.write("\n".join(logs))
```

## 静态 HTML / 构建产物

插件 popup/options 或普通静态页可用 `file://` 预览：

```python
from pathlib import Path
from playwright.sync_api import sync_playwright

url = Path("dist_chrome/popup.html").resolve().as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, channel="chromium")
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.goto(url)
    page.screenshot(path="test-results/popup-static.png", full_page=True)
    browser.close()
```

## 证据要求

- 截图放 `test-results/`，命名建议：`<scope>-<state>.png`，如 `login-success.png`、`generate-error.png`。
- console/network 输出只摘要关键错误、状态码、路径、响应形状和耗时，不贴密钥、Token、Cookie、完整用户输入、完整 prompt、完整 response body。
- 失败时记录：操作步骤、实际现象、错误日志、截图路径、下一步。
- `browser-smoke` 证据要标明不可自动回归；`e2e-test` 证据要写明测试文件或脚本。

失败证据格式：

```text
页面：/login
操作：填写邮箱 -> 点击登录
实际：按钮进入 loading 后不跳转
console：TypeError: <摘要>
network：POST /api/login -> 500
截图：test-results/login-error.png
下一步：交给 project-debug 定位 API 错误
```

## 常见失败

| 现象 | 处理 |
| --- | --- |
| `command not found` | 执行准备步骤；失败则用 `npx --yes`；仍失败标阻塞 |
| 提示要下载浏览器 / `Executable doesn't exist ... chromium_headless_shell-<rev>` | 缓存若有完整 `chromium-<rev>`，改用 `channel:'chromium'` 复用，零下载；或用系统 `channel:'chrome'`；都没有再 `npx playwright install chromium` |
| 元素找不到 | 先 `snapshot` / Python DOM 侦察；优先补 `data-testid` |
| 登录态丢失 | 使用 `open --persistent` + `goto` |
| 页面加载超时 | 检查 dev server、端口、终端日志 |
| 动态 DOM 未出现 | 等 `networkidle` 或具体 `wait_for_selector` |
