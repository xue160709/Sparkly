# 异步交互状态坏味道

用这份清单补充主流程，不要机械套用。优先找能造成用户可见错乱的状态不一致。

## State 与 Ref 不一致

- UI 清了 `useState`，但 `useRef` 仍保留旧值。
- 输入框 value 清空，但 selection、draft range、autocomplete trigger 仍指向旧文本。
- store 更新了当前实体，组件 ref 仍指向上一条 thread/request/project。
- callback 读取 ref，render 读取 state，两个来源没有统一写入口。

## 旧事件污染新状态

- submit/cancel 后，旧 partial/final/progress 事件继续写当前输入框。
- route/thread/project 切换后，旧请求结果写到新视图。
- native 权限回调晚到，重新启动已经取消的任务。
- WebSocket/IPC 事件没有 request id、session id、generation 或 active target 校验。

## 取消不彻底

- cancel 只关闭弹窗或按钮 active 态，没有 abort request。
- cancel 后未清 timer、listener、promise waiter。
- cancel 后 pending permission/confirmation 仍能 resolve。
- cancel 不清理临时 draft，导致下一次开始时继承旧片段。

## 提交边界不清

- submit 时 async 输入仍 active，例如语音仍在 transcribing、上传仍在解析。
- 先清空输入，再被 late final 回写。
- 先乐观切页，再因失败没有回滚或错误提示。
- submit 使用 props/state 的旧值，而不是最新 ref 或受控 value。

## 焦点所有权漂移

- 输入框旁的 icon button 在 `mousedown` 后抢走焦点，异步文本进入了受控 value，但用户继续键入时不进输入框。
- 语音、粘贴、上传解析等会继续写入 composer，但没有恢复 `document.activeElement`、caret 或 selection。
- 弹窗、popover、权限提示关闭后，焦点落在已隐藏/disabled 的按钮上。
- 切换 thread/project 后，旧输入框的 selection ref 被新输入框复用，导致插入位置错误。
- 只验证 value 变化，没有验证用户下一次键盘输入、IME 输入或屏幕阅读器焦点。

## 可见状态互相打架

- Header 显示 processing，Toast/status 又被 stale event 改成 inserted/cancelled。
- 按钮 disabled，但后台动作仍 active，用户无法停止。
- title 显示取消，aria-label 仍说停止。
- Sidebar 显示等待确认，modal 已经关闭且任务其实恢复 running。

## 乐观更新缺少失败面

- 确认后立即移除弹窗，但 IPC/网络失败时没有重试入口。
- 用户消息已插入 transcript，但 transport 失败只追加错误，没有恢复草稿。
- 权限 allow/deny 没有返回 ok，前端无法知道 main process 是否接收。

## 验收时必须追问

- 这个交互的事务边界在哪里？
- 哪些事件可以在边界之后到达？
- late event 到达时由谁判断它已经过期？
- 清理状态是否覆盖 state、ref、timer、listener、external service？
- 触发按钮之后焦点和 selection 归谁？后续键盘输入会进入哪里？
- 如果用户重复触发，会产生第二个请求还是被幂等处理？
- 如果真实系统权限弹窗停留很久，取消是否仍然有效？
