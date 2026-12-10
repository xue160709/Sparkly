# Verifier Thread 合同与隔离

用于真实 UI、GUI、跨窗口或必须跨轮保留运行态的正式验收。单模块或纯静态验收不必建立独立工作单。

工作单必须绑定精确 `verify_commit`。commit、Acceptance revision、目标环境或写入权任一改变，旧结论失效并建立新 attempt；工作区未提交产品修改不得混入该版本的证据。

## 何时并行（启用判断）

| 情形 | 建议 |
| --- | --- |
| 本轮验收范围含多个独立模块，且各模块有动态场景 | 可并行，前提是版本、数据和运行态可隔离 |
| 单模块、或本轮主要是全局静态验证（lint/test/typecheck 一次跑完） | ❌ 不并行，主会话直接按正式验收流程跑 |
| 模块间强耦合、必须串行共享同一外部状态（如同一登录态/同一限流 Key 且无法隔离） | ❌ 或仅对可隔离模块并行，耦合模块串行 |

## 分片单元

一个独立 Acceptance 范围对应一个 Verifier Work Order。Verifier 只写隔离证据目录或返回结构化结果；GWT、TODO 和共享汇总由协调者单写。

## map-reduce 模型

```text
主会话（orchestrator / reduce）
├─ 0. 主工作区 preflight 只做一次：装依赖 + 备好浏览器 + 启动并健康检查一个共享服务
├─ 1. 固定合同：verify_commit + Acceptance revision + 本轮范围
├─ 2. 全局静态验证只跑一次：lint / test / typecheck（按验收范围执行）
├─ 3. 分发：每个独立范围一个绑定同一 verify_commit 的 Verifier Work Order
│      ├─ verifier A → BASE_URL=http://127.0.0.1:3100  namespace=paper-import      test-results/paper-import/
│      ├─ verifier B → BASE_URL=http://127.0.0.1:3100  namespace=select-sentence   test-results/select-sentence/
│      ├─ verifier C → BASE_URL=http://127.0.0.1:3100  namespace=sentence-parse    test-results/sentence-parse/
│      └─ verifier D → BASE_URL=http://127.0.0.1:3100  namespace=plain-explanation test-results/plain-explanation/
│      每个 Verifier：跑自己场景 → 写独立证据 → 返回结构化摘要
└─ 4. reduce：汇总各 worker 摘要 + 全局静态结果
       → 统一同步 active change TODO + 验证记录（单写者）
       → 写 test-results/verification-summary.md（模板见 verification-summary-template.md）
       → 汇报范围/强度/通过失败跳过/阻塞
```

## 共享资源冲突与隔离（必须遵守）

| 冲突点 | 风险 | 隔离做法 |
| --- | --- | --- |
| **依赖 / 浏览器二进制** | 独立环境依赖可能漂移或被误改 | 编排者在固定 commit 上 preflight；Verifier 不修改共享依赖，只把输出写入证据目录 |
| **TODO.md** | 多 Verifier 同时写验收项 / 验证记录互相覆盖 | Verifier 不碰 TODO；只有协调者在 reduce 阶段单写（⟵ 边界2） |
| **dev server / preview** | 每个环境启服务会争抢端口和缓存 | 可复用经健康检查的只读 Base URL；需要独立状态时使用独立端口 |
| **应用数据** | 多个 context 仍可能写入同一后端账号或持久化记录 | 每个 Verifier 使用独立测试账号、记录前缀或 namespace；无法隔离时串行 |
| **test-results/** | 同名截图/日志覆盖 | 每个 Work Order 写独立 `test-results/<scope>/` 子目录 |
| **浏览器/GUI** | 同一 tab、profile 或窗口会互相污染 | 使用独立 context、profile 或窗口；无法隔离时串行 |
| **外部 Key / 上游限流** | 多模块并发打同一远程 API 触发限流 | 共用 Key 的模块按 prompt 限流/串行/重试；必要时这些模块降为串行 |
| **verification-summary.md** | 多写者冲突 | 只由协调者在 reduce 写；Verifier 只返回摘要片段 |

协调者通过当前运行表面可用的 Thread 能力发起和回收工作单；这里不硬编码平台接口、字段或模型档位。无法建立独立运行态或不满足隔离条件时串行验证，并如实记录独立性降级。

## 标准工作单提示（每个 Verifier 一份，自包含）

```text
你是独立 Verifier。先读取指定 Acceptance（唯一验收合同）。

verify_commit：<完整 commit id>
模块 slug：<模块-slug>
契约路径与 revision：<路径与版本>
主框架：<Next.js | Electron | vite-web-extension>
验证类别：正式验收（project-verify）
共享 Base URL：<例如 http://127.0.0.1:3100；只访问，不启动服务>
测试数据命名空间：<模块 slug / 独立账号 / 记录前缀>
证据目录：test-results/<模块-slug>/（截图/日志只写这里）
外部依赖：<API Key 是否可用 / 是否需限流串行 / 浏览器用 Playwright 独立 context>

前置：依赖、浏览器和服务状态由协调者说明。不得修改共享依赖；Base URL 或目标环境与工作单不一致时 STOP。

逐条执行场景并采集证据。不要碰产品代码、契约正文、TODO 或共享汇总；无证据不得报 PASS。发现失败先冻结证据并回报，不与 Builder 协商通过标准或帮助调绿。
返回 verify_commit、场景计数、命令与退出码、证据路径、失败/跳过和越界检查。
```

## reduce 阶段主会话职责

0. 发单前确认 `verify_commit`、依赖、浏览器/GUI、服务健康和数据隔离；不给 Verifier 共享可写依赖。
1. 为每个范围下发精确合同、运行目标、隔离证据目录和 STOP 条件；不下发产品代码文件 allowlist。
2. 收集摘要；逐个核对 commit、证据、Acceptance/Design 映射和失败/跳过。过期或环境不一致的结果不得消费。
3. 证据已消费或明确丢弃后回收运行资源；不使用强制清理掩盖未导出的证据。
4. 合并全局静态结果 + 各模块场景计数。
5. 按各模块「TODO 是否可勾」建议**单写**同步 active change TODO（全场景 PASS → `[x]`；有 FAIL/SKIPPED/未实现 → 保持 `[ ]` 并注明），追加验证记录。
6. 写 `test-results/verification-summary.md`（跨 Agent 交接）。
7. 停止共享服务；汇报范围、Verifier 数、通过/失败/跳过、阻塞和证据路径。
