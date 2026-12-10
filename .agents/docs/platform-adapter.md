# Codex platform adapter

本文件只记录客户端接口名与机器字段；治理层只使用“创建 → 保存可恢复标识 → 等待 → 读取权威结果 → 审查”的语义。

| 语义动作 | 当前接口 | 关键字段 |
| --- | --- | --- |
| 创建独立任务 | `create_thread` | `threadId`；worktree 准备中可能先返回 `clientThreadId`；保存 `hostId` |
| 等待状态变化 | `wait_threads` | 每个目标使用 `threadId`、`hostId` 与上次 `cursor`；避免高频轮询 |
| 读取权威历史或 final | `read_thread` | `threadId`、可选 `hostId`；按需包含输出 |
| 发送同工单补充 | `send_message_to_thread` | `threadId`、可选 `hostId`；目标/基线/所有权变化时不复用旧任务 |

创建返回 `clientThreadId` 时，状态先记为 resolving；等平台解析出正式 `threadId` 后才记 running、写 ORCH 或执行 peer activation（⟵ 边界4）。等待应携带最新 cursor，超时只表示暂时无新事件；完成、需要用户输入或停止上报才触发协调动作。

独立任务的基线环境由创建接口选择：Git 项目默认按合同使用 worktree；只有工单明确要求共享当前未提交状态且并发写入安全时使用 local。跨主机操作要保存并传回 `hostId`。
