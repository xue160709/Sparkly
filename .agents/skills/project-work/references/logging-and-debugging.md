# 注释、运行证据与调试探针（project-work）

**本文件与主 Skill 中的「注释与调用日志（风险分级）」章节配套；写 API / IPC / 第三方请求、storage 读写、降级/重试或复杂数据转换代码时按风险遵守。**

本参考自包含；使用 `project-work` 时按改动风险加载，不依赖仓库级自动注入规则。

## 何时补中文注释

本轮新增或修改以下代码时，应补**简短中文注释**，解释意图、边界或失败处理：

| 场景 | 注释重点 |
| --- | --- |
| API / IPC / 第三方请求封装 | 为什么在这里做封装；入参摘要、返回形态、安全边界 |
| 鉴权、Key、隐私数据处理 | Key 从哪里读；哪些数据不能进入客户端或日志 |
| 降级、重试、缓存 miss | 为什么走该分支；用户会看到什么反馈 |
| 复杂数据转换 / 状态流 | 输入输出结构、排序/过滤/合并规则、边界情况 |
| 非显而易见的业务判断 | PRD/TODO 里的依据或产品取舍 |

不要机械注释简单赋值、纯类型声明、显而易见的 JSX 结构或第三方样板代码。注释应短，优先写在复杂块或关键分支前。

## 运行证据级别

### 必须有脱敏运行证据

| 场景 | 示例位置 |
| --- | --- |
| API Route / 第三方 API 调用 | Next.js Route Handler、Server Action、fetch 封装、AI / 模型服务 |
| IPC handler / Electron main-preload 边界 | preload `contextBridge` 暴露的方法、main 里 `ipcMain.handle` |
| 浏览器插件 background 发起远程请求 | service worker 里 fetch |
| 鉴权、Key 读取、权限申请 | 环境变量读取、用户 Key 保存、manifest permissions |
| 持久化写入失败分支 | `localStorage`、`chrome.storage.local`、本地文件写入 |
| 降级、重试、缓存 miss、外部服务失败 | 分支入口与最终结果 |

### 建议有运行证据

- 复杂数据转换
- 多状态业务流程
- 难以通过 UI 直接观察的后台任务

### 不需要机械加日志

- 纯 UI 展示组件
- 纯样式修改
- 简单类型声明
- 静态 fixture
- 无 I/O 的小工具函数

## 每条运行证据至少包含

1. **调用入口**（模块/函数名，统一前缀如 `[闪写/API]`）
2. **关键参数摘要**（mode、模板 id、输入长度、路径；**不是**全文）
3. **成功或失败结果**（status、耗时 ms、结果条数）
4. **失败时错误原因**（`error.message` 或脱敏 code）

## 禁止输出

- API Key、Token、Bearer 全文
- 用户输入原文、隐私字段
- 完整 request/response body

## 推荐写法

优先沿用项目已有 logger；没有统一 logger 时，可以使用以下脱敏 `console.log` / `console.error` 写法。

### Next.js Route Handler / Node

```ts
export async function POST(req: Request) {
  const tag = '[api/generate]'
  const body = await req.json()
  const inputLen = typeof body.topic === 'string' ? body.topic.length : 0
  console.log(tag, 'enter', { mode: body.mode, templateId: body.templateId, inputLen })

  try {
    const t0 = Date.now()
    // LLM 调用统一走服务端封装，避免 Key 进入客户端并便于集中处理降级。
    const results = await callLlm(body)
    console.log(tag, 'success', { count: results.length, ms: Date.now() - t0 })
    return Response.json({ results })
  } catch (err) {
    const message = err instanceof Error ? err.message : 'unknown'
    console.error(tag, 'fail', { inputLen, message })
    return Response.json({ error: '生成失败' }, { status: 500 })
  }
}
```

### Electron main

```ts
ipcMain.handle('app:generate', async (_e, payload) => {
  console.log('[main/generate] enter', { mode: payload.mode, inputLen: payload.text?.length ?? 0 })
  // ...
})
```

### Chrome Extension background

```ts
// background 负责持有 Key 并发起远程请求，content script 不直接接触密钥。
console.log('[bg/fetch] enter', { url: redactUrl(url), inputLen })
```

### 前端调用封装（可选 debug）

```ts
console.log('[client/generate] request', { mode, inputLen })
// 失败时 console.error，成功时 console.log 结果条数即可
```

## 自检（写代码后立即核对）

- [ ] 本轮新增/修改的复杂逻辑、API/IPC/第三方请求、storage、降级/重试路径有简短中文注释
- [ ] 每个新建/修改的高风险 API Route、LLM 封装、IPC handler、background fetch 都有 enter + success/fail 脱敏运行证据
- [ ] 运行证据里没有 Key、Token、用户原文
- [ ] 错误分支有 `console.error`，不是静默 `catch {}`
- [ ] 重试/降级分支有单独 log 说明走了哪条路径

## 与 project-debug 的关系

用户报告 bug 时用 `project-debug` Skill；开发阶段按本文件预埋脱敏运行证据，便于项目本地 Playwright、Agent 浏览器、`playwright-cli console` 或终端输出定位。
