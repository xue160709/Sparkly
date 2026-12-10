# 加深（Deepening）

在考虑依赖的前提下，如何安全地将一组 shallow module 加深。假定已掌握 [LANGUAGE.md](LANGUAGE.md) 词汇 —— **module**、**interface**、**seam**、**adapter**。

## 依赖分类

评估加深候选时，对其依赖分类。类别决定加深后的 module 如何跨 seam 测试。

### 1. 进程内（In-process）

纯计算、内存状态、无 I/O。始终可加深 —— 合并 module，直接通过新 interface 测试。无需 adapter。

### 2. 本地可替换（Local-substitutable）

有本地测试替身（Postgres 用 PGLite、内存文件系统）的依赖。替身存在即可加深。加深 module 在测试套件中用替身运行测试。seam 在内部；module 的 external interface 上无 port。

### 3. 远程但自有（Ports & Adapters）

跨网络边界的自有服务（微服务、内部 API）。在 seam 处定义 **port**（interface）。deep module 拥有逻辑；传输作为 **adapter** 注入。测试用 in-memory adapter。生产用 HTTP/gRPC/queue adapter。

建议表述示例：*「在 seam 处定义 port，生产用 HTTP adapter、测试用 in-memory adapter，使逻辑集中在一个 deep module 中，即便部署跨网络。」*

### 4. 真外部（Mock）

不可控的第三方服务（Stripe、Twilio 等）。加深 module 将外部依赖作为注入 port；测试提供 mock adapter。

## Seam 纪律

- **一个 adapter = 假想的 seam。两个 adapter = 真实的 seam。** 除非至少两个 adapter 有理由（通常 production + test），否则不要引入 port。单 adapter seam 只是间接层。
- **Internal seams vs external seams。** deep module 可有 internal seams（implementation 私有、供自身测试）以及 interface 处的 external seam。不要因为测试使用 internal seams 就把它们暴露到 interface。

## 测试策略：替换，不要叠层

- shallow module 上的旧单元测试，在 deepened module 的 interface 处有测试后即成为浪费 —— 删除它们。
- 在 deepened module 的 interface 处写新测试。**Interface 即测试面**。
- 测试通过 interface 断言可观察结果，而非内部状态。
- 测试应能经受内部重构 —— 描述行为，而非 implementation。若 implementation 一变测试就必须改，说明测试越过了 interface。
