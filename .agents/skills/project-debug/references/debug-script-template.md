# 最小诊断脚本与测试

用于绕开复杂 UI、重复执行失败路径，或直接验证一个模块、边界和数据转换。诊断入口使用项目已有语言和测试栈，不为 Debug 额外引入另一套运行时。

## 选择产物

| 目标 | 首选产物 | 收尾 |
| --- | --- | --- |
| 只为本轮采集一次证据 | 临时脚本、Debugger 操作或最小命令 | 修复后删除，结果写入 Debug 摘要 |
| 能稳定复现领域逻辑或回归风险 | 项目原生单元/集成测试 | 使用项目正式测试命名和入口 |
| 涉及 UI、设备、权限或生命周期 | 平台测试、可重复 smoke 或明确人工步骤 | 保存目标、步骤、结果和必要日志 |
| 涉及 HTTP/API | 项目原生客户端测试或脱敏 curl/脚本 | 断言状态码、响应形状和失败分支 |

## 最小结构

无论使用 Swift、Python、TypeScript 或其它语言，诊断产物都应包含：

1. 固定输入与必要环境前提。
2. 一个待验证假设。
3. 可观察的 PASS/FAIL 或测试断言。
4. 脱敏的实际结果摘要。
5. 非零失败状态，或由测试框架报告失败。

一次只验证一个主要变量；多个假设拆成独立测试。

## Swift 示例

优先把纯逻辑收进 XCTest 或 Swift Testing：

```swift
import Testing
@testable import AppModule

@Test func preservesDraftWhenSaveFails() async throws {
    let store = DraftStore(persistence: FailingPersistence())

    await store.save("draft")

    #expect(store.visibleDraft == "draft")
    #expect(store.lastError != nil)
}
```

若问题依赖 SwiftUI 生命周期、MainActor 或系统权限，测试中明确运行目标和 Actor；无法自动化时记录最小人工步骤与 OSLog 摘要。

## Python 示例

```python
def test_invalid_record_is_rejected():
    result = normalize_record({"id": None})
    assert result.is_error
```

优先使用项目现有虚拟环境和 pytest 配置。

## TypeScript 示例

```typescript
import { expect, it } from 'vitest'

it('restores the visible state after persistence fails', async () => {
  const state = await saveWithFallback({ persistence: 'failing-fixture' })
  expect(state.error).toBeTruthy()
  expect(state.pending).toBe(false)
})
```

浏览器和 API 场景按需使用项目已有 Playwright、Vitest 或脚本入口。

## 收尾标准

- 临时产物已经删除，或明确转成正式回归测试。
- 测试名称描述失败行为，不使用永久的 `debug-*` 模糊命名。
- Debug 摘要记录使用的语言/工具、假设、结果和是否保留。
- 输出不包含 Key、Token、账号、真实用户输入或隐私原文。
