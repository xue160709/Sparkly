# 浏览器与 API 排查

用于页面空白、按钮无响应、请求失败、数据没有刷新等浏览器相关问题。

## 前置

使用浏览器工具前，必须先读取并遵守：

```text
../../project-verify/references/browser-playwright.md
```

重点是工具优先级、`test-results/` 截图目录、证据脱敏和不要反复执行失败命令。优先使用项目本地 Playwright / `npx playwright` / Agent 自带浏览器；`playwright-cli` 只是可选工具。

## 主动扫描

```bash
# 项目已有 e2e 时优先
npx playwright test

# 可选探索型工具
playwright-cli open http://localhost:4000 --persistent
playwright-cli console
playwright-cli network
playwright-cli screenshot --filename=test-results/debug-initial.png
```

如果 CLI 不可用，按 `browser-playwright.md` 使用项目现有自动化入口或当前运行表面提供的浏览器能力，也可退回 curl、服务端日志、项目测试和人工截图。

## 服务检查

```bash
# 确认服务响应状态码
curl -s -o /dev/null -w "%{http_code}" http://localhost:4000

# 检查健康接口
curl -s http://localhost:4000/api/health

# 检查端口占用
lsof -i :4000
```

## API 检查

```bash
# GET
curl -s -w "\n%{http_code}" http://localhost:4000/api/example

# POST
curl -s -X POST http://localhost:4000/api/example \
  -H "Content-Type: application/json" \
  -d '{"key":"value"}'

# 响应时间
curl -s -w "%{time_total}" -o /dev/null http://localhost:4000/api/example
```

记录时只保留关键摘要：路径、方法、状态码、响应形状、耗时、错误原因。不要记录 Token、Cookie、完整隐私文本。

## 操作后读取证据

```bash
# 清理旧 console，避免误判
playwright-cli eval "console.clear()"

# 执行用户操作
playwright-cli fill "data-testid=login-input-email" "admin@test.com"
playwright-cli click "data-testid=login-btn-submit"

# 再读取 console 和 network
playwright-cli console
playwright-cli network
```

若选择器不稳定，读取 `../../project-verify/references/selector-and-testid.md`，优先使用语义选择器；必要时补稳定 `data-testid` 后再验证。

## 常见证据链

页面空白：

```text
console 是否有运行时异常
  -> network 是否 failed / pending
  -> DOM 是否有内容但被 CSS 隐藏
  -> 入口组件是否挂载
  -> 数据初始态是否提前 return null
```

按钮无响应：

```text
selector 是否点到真实按钮
  -> handler 是否触发
  -> request 是否发出
  -> state 是否更新
  -> render 是否读取新 state
```

请求失败：

```text
请求方法/路径/参数摘要
  -> 状态码与响应形状
  -> server 日志或 Route Handler 入口
  -> 第三方 API / Key / 超时 / 降级
```

## 证据摘要格式

```text
页面：/login
操作：填写邮箱 -> 点击登录
console：无运行时错误 / 有 <错误摘要>
network：POST /api/login -> 401 / pending / failed
截图：test-results/login-failure.png
初步判断：请求已发出，失败在 API 返回或前端错误处理
```

证据脱敏：不要保存 Token、Cookie、API Key、Authorization、完整用户输入、完整 prompt 或完整响应正文；只保留路径、状态码、字段是否存在、长度、耗时和错误摘要。
