# 平台与语言适配

用于非浏览器故障，或问题主要发生在编译器、设备、进程、系统框架和语言运行时中。先识别仓库已有入口，再选择最短证据链；不要为了统一流程把项目转换成 TypeScript 调试。

## 入口识别

| 项目信号 | 优先证据与工具 |
| --- | --- |
| `.xcodeproj`、`.xcworkspace`、`Package.swift` | Xcode/xcodebuild、XCTest/Swift Testing、设备或模拟器日志、崩溃栈、OSLog |
| `build.gradle*`、`settings.gradle*` | Gradle task、单测、设备日志、崩溃栈 |
| `pyproject.toml`、`requirements*.txt` | 项目虚拟环境、pytest、traceback、应用日志 |
| `Cargo.toml` | cargo check/test、panic/backtrace、tracing/log |
| `go.mod` | go test、race detector、panic stack、结构化日志 |
| `package.json` | 项目 scripts、测试框架、Node/浏览器/桌面运行日志 |

仓库事实优先于这张表：已有 Makefile、CI 命令、README 或测试方案时沿用项目入口。

## Swift / Apple 平台

1. 确认失败发生在编译、链接、安装、启动、运行时、异步任务、持久化还是 UI 状态。
2. 保留首个编译错误或首个属于项目代码的崩溃栈帧；后续连锁错误只作背景。
3. 指明运行目标：macOS、iOS 设备或模拟器、系统版本、Scheme 与配置。
4. 逻辑问题优先写最小 XCTest/Swift Testing；生命周期、权限、窗口、通知和系统框架问题保留 OSLog 或测试诊断。
5. 涉及 MainActor、Task、Combine、Observation 或 callback 时，记录执行顺序、线程/Actor 和取消状态，不只看最终值。

## 通用原生应用

- 崩溃：异常类型 → 首个有效项目栈帧 → 触发输入 → 生命周期/线程/资源状态。
- 启动失败：构建产物 → 配置/签名/权限 → 安装 → 入口初始化 → 首个失败日志。
- 状态异常：用户动作 → 领域状态 → 持久化/进程边界 → UI 映射 → 恢复路径。
- 偶现问题：记录时间、设备/进程、并发顺序和相关 ID 摘要；用可控制的最小测试提高复现率。

## 证据边界

- 只保留问题所需的堆栈、错误码、调用顺序和脱敏状态摘要。
- 设备标识、账号、路径中的真实姓名、Token、用户内容和完整数据库记录必须脱敏。
- 符号化失败或外部框架没有源码时明确标为证据缺口，不把猜测写成根因。
