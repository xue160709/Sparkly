# Debug 检查清单

## 新手证据包

当用户只说“不行”“崩溃了”“页面空白”“报错了”时，先收集这些信息；能由当前 Agent 主动读取的不要推给用户：

- [ ] 运行命令 + 终端最后 30-80 行错误。
- [ ] 目标平台、设备/模拟器/进程与异常状态描述。
- [ ] 命中浏览器时有 Console/Network 摘要；命中原生应用时有崩溃/设备/系统日志摘要。
- [ ] Key / Token 状态：已配置 / 未配置 / 不确定；禁止粘贴原文。
- [ ] 复现步骤：入口、操作、预期、实际。

页面空白优先按这条分流：

```text
dev server 是否启动
  -> Console 是否报错
  -> Network 是否有失败请求
  -> API/静态资源响应是否异常
  -> 再读源码定位事件、状态或渲染链路
```

## 开始前

- [ ] 已读取 `TODO.md` 和相关 `changes/<change-id>/ExampleMapping.md` 的验收契约。
- [ ] 已确认问题入口、触发步骤、预期行为、实际行为。
- [ ] 已确认语言、平台、构建系统、运行目标与测试命令。
- [ ] 涉及浏览器时已读取 `../../project-verify/references/browser-playwright.md`。

## 证据采集

- [ ] 已采集与当前平台匹配的运行时、构建、测试、设备、浏览器或服务日志。
- [ ] API 问题有请求状态与响应形状；原生问题有首个有效栈帧或系统错误码。
- [ ] 必要时使用项目原生语言的最小脚本或测试验证边界。
- [ ] 截图、日志或测试结果能说明实际状态。
- [ ] 修改前已判断根因是直接可见，还是只能看到最终症状。
- [ ] 根因直接可见时没有机械增加日志；存在观测盲区时已由当前 Agent 自主补最小探针。

## 定位

- [ ] 已用 `rg` 找到事件 handler、API 路由、状态更新或数据转换位置。
- [ ] 本轮读过且属于 bug 链路的代码已检查是否缺少解释性注释。
- [ ] 高风险入口、分支、I/O、状态更新或失败路径已检查是否缺少脱敏运行证据点。
- [ ] 每条临时探针都用于区分竞争假设或确认关键边界，没有无目的打印。
- [ ] 用户关闭诊断日志时已停止新增并关闭/删除本轮临时探针，未绕过用户选择。
- [ ] 每次只改一个主要可疑点。
- [ ] 已确认根因，不只是修了表面现象。
- [ ] 已区分根因、诱因和连锁报错，没有被后续噪声带偏。

## 修复

- [ ] 改动范围尽量小。
- [ ] 没有回滚用户已有无关改动。
- [ ] 本轮读过且属于 bug 链路的无注释关键代码已补中文注释。
- [ ] 高风险入口、分支、I/O、状态更新或失败路径已有脱敏运行证据。
- [ ] 跨进程/线程、系统框架、API、IPC、持久化或第三方请求等高风险路径已按项目规范补长期证据点。
- [ ] 临时探针已删除或整理为长期脱敏日志。
- [ ] 新增注释说明为什么这样做或观察什么，不复述代码表面动作。

## 验证

- [ ] 编译器检查、lint、类型检查、测试或相关 smoke 至少执行可用项；完整 build 只在问题涉及构建/启动/产物或用户明确要求时执行。
- [ ] 原复现路径已重新执行。
- [ ] 原路径仍失败时已回到证据采集，没有继续无新证据的猜测性修改。
- [ ] 能由当前 Agent 构建、复现和读取的诊断没有转交用户；等待用户复现时未宣称完成。
- [ ] 失败、跳过或阻塞有清楚原因。
- [ ] 已判断是否需要回到 `project-verify` 复验并更新 active change TODO。
- [ ] `test-results/debug-summary.md` 已写入或说明无需写。
- [ ] TODO.md 已回写。

## 常用入口示例

```bash
# 搜索
rg -n "login|auth|handleSubmit|fetch|axios" .

# 浏览器
playwright-cli console
playwright-cli network
playwright-cli snapshot
playwright-cli screenshot --filename=test-results/debug.png

# API
curl -s http://localhost:4000/api/example
curl -s -o /dev/null -w "%{http_code}" http://localhost:4000/api/example

# 端口
lsof -i :4000

# Swift Package
swift test

# Xcode 项目（按实际 project/scheme/destination 替换）
xcodebuild test -project App.xcodeproj -scheme App -destination 'platform=macOS'

# Python
python -m pytest
```

## 汇报模板

```text
根因：<一句话>
改动：<文件和行为>
验证：<命令 / 浏览器证据>
TODO：<已回写内容 / 未回写原因>
复验：<原复现路径是否通过；是否需要 project-verify>
剩余风险：<无 / API Key 不可用 / 外部服务待用户本地确认>
```
