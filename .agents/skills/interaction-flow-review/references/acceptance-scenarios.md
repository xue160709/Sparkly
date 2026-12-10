# 交互验收场景模板

用于把 review 结论转成可执行验收。根据实际产品删减。

## 状态矩阵

| 阶段 | 触发事件 | 内部状态 | 可见 UI | 禁用/可点击 | 退出条件 | 验收点 |
| --- | --- | --- | --- | --- | --- | --- |
| idle | 用户尚未开始 | 无 pending request | 默认输入态 | 主操作可点击 | start | 无旧 draft/旧错误 |
| starting | 点击开始 | request/helper 初始化 | loading/status | 可取消 | listening/error/cancel | 重复点击幂等 |
| active | 输入/上传/录音中 | session/request active | active 指示 | stop/cancel 明确 | final/cancel/error | partial 不破坏用户编辑 |
| submitting | 提交/确认 | transport pending | processing | 防重复提交 | accepted/failed | 输入边界已收口 |
| running | 后端/agent 处理中 | request id active | transcript streaming | stop 可用 | result/error/cancel | late event 只写对应 request |
| waiting | 权限/用户输入 | prompt pending | modal/status | allow/deny | resume/deny/cancel | 确认后状态恢复 running |
| success | 完成 | no pending | done/status | 下一步可用 | idle | 临时状态清理完 |
| error | 失败 | no stale pending | error + recovery | retry/edit 可用 | retry/cancel | 不丢用户输入 |
| cancel | 用户取消 | abort/invalidate | cancelled/status | 可重新开始 | idle | 旧回调失效 |

## 手工验收脚本

### 基础路径

1. 从 idle 触发交互。
2. 观察 active 状态是否有明确反馈。
3. 提交或确认。
4. 验证输入、状态文案、按钮、焦点、transcript/sidebar 是否同步进入下一阶段。
5. 等待完成，验证临时状态全部清理。

### 竞态路径

1. active 中快速重复点击主按钮。
2. active 中立即按 Enter 提交。
3. active 中取消，再等待 5-10 秒确认旧事件不会回写。
4. 提交后立即切换路由/线程/项目。
5. 权限弹窗出现后 allow，再观察状态是否马上离开 waiting。
6. 权限弹窗出现后 deny，验证错误/拒绝状态和恢复路径。
7. 模拟 transport 失败，确认用户输入可恢复或错误可重试。

### 焦点与输入目标专项

1. 先聚焦输入框并把光标放在文本中间，再点击输入区旁的图标按钮（语音、附件、发送、模型、权限等）。
2. 验证按钮点击后 `document.activeElement`、可见 caret 或产品定义的焦点目标正确；如果后续文字应进入输入框，焦点必须回到输入框。
3. 验证 selection/caret 没有被重置到错误位置；异步 partial/final、粘贴、手动输入都写入同一 draft range。
4. 在按钮点击后立即键入文字或使用 IME，确认文字进入预期输入框且不会被 late event 覆盖。
5. 在 active 状态下停止、取消、提交、切换线程/路由，再验证焦点不会落到已失效按钮或错误输入框。

## 自动化建议

- 把纯状态机抽到可测试模块，直接模拟事件顺序。
- 给 late event 写测试：`start -> partial -> submit/cancel -> final`。
- 给视图切换写测试：`request A active -> switch to B -> A result`。
- 给权限恢复写测试：`permission_request -> resolve -> running`。
- 给焦点回归写测试或手工脚本：点击辅助按钮后断言 active element、selection 和输入 value。
- 如果 native/browser API 难以自动化，至少 mock bridge 并验证前端状态。

## 验收报告格式

```markdown
## 待验收场景建议

审查判断：无阻塞 / 有条件 / 有阻塞（这是审查意见，不是验收结论——「通过」的签发权只在 project-verify）

### 已验证
- 场景：
- 命令或手工步骤：
- 证据：

### 发现问题
1. [P?] 文件:行号 - 问题标题
   - 复现：
   - 影响：
   - 修复建议：

### 剩余风险
- 未覆盖设备/权限/网络/读屏：
- 建议补测：
```
