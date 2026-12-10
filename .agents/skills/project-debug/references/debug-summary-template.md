# Debug 交接摘要模板

用于 `test-results/debug-summary.md`。目标是把本轮定位过程沉淀为跨 session、跨 Agent 可接力的证据，而不是只留在聊天记录里。

```markdown
# Debug Summary

日期：YYYY-MM-DD
执行者：<Agent / 人>
对应 TODO / Acceptance：<T-* / AC-* / 无>
问题入口：<页面 / API / 命令 / 扩展入口>

## 现象

- 触发步骤：
- 预期行为：
- 实际行为：
- 初始证据：<截图 / console / network / server / test>
- 新手证据包：
  - 运行命令与终端摘要：
  - 截图或异常状态：
  - Console：
  - Network：
  - Key / Token 状态（不贴原文）：

## 根因

一句话根因：<...>

证据链：
1. <证据 1>
2. <证据 2>
3. <证据 3>

## 改动

| 文件 | 改动摘要 | 是否含长期日志/注释 |
| --- | --- | --- |
| `<path>` | | 是/否 |

## 复验

| 项目 | 结果 | 证据 |
| --- | --- | --- |
| 原复现路径 | ✅/❌/⚠️ | |
| lint / typecheck / test / smoke | ✅/❌/⚠️ | |
| 浏览器截图 / console / network | ✅/❌/⚠️ | |

## 临时探针收尾

- 已删除 `[debug:*]`：是/否
- 保留为长期日志：<说明命名、脱敏和覆盖的成功/失败路径>

## TODO 回写

- 已回写：<位置>
- 未回写：<原因>

## 下一步

- 是否需要 `project-verify` 复验打勾：是/否；范围：<change TODO ID / Acceptance ID>
- 剩余风险：<API Key / GUI 环境 / 外部服务 / 人工确认>
```
