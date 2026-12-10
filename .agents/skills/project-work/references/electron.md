# Electron 开发参考（project-work）

仅在 TODO §1 的 `Framework Adapter ID` 为 `electron` 时读取。

## 官方起点与版本来源

- 使用 Electron、electron-vite、React 和 TypeScript。
- 新项目使用 electron-vite 官方脚手架：

```bash
npm create @quick-start/electron@latest <临时目录名> -- --template react-ts
```

- 准备完成的仓库根目录通常已有 PRD、TODO、README 和 `.agents/`，不要让生成器覆盖这些文件。使用 `mktemp -d` 或平台等价方式取得明确的临时目录，在其中生成官方模板，再把模板代码与配置按 diff 合入仓库根目录并修正包名等项目元数据；确认合入后只清理该临时目录。最终根目录直接包含 `package.json`、锁文件、`electron.vite.config.ts` 和 `src/main|preload|renderer`，不保留嵌套应用目录。
- 不使用 `npm create electron-vite@latest`；它不是 electron-vite 官方 `@quick-start/electron` 生成器，会产生不同配置与目录约定。
- 不永久硬编码 Electron 大版本。优先采用当前官方模板解析出的 Electron、electron-vite、Vite 和 React 组合并提交锁文件；已有锁文件时沿用兼容组合。包管理器报告 engine/peer 冲突时暂停升级，不靠手工猜测版本绕过。
- 网络受限而无法运行官方生成器时，可按本 reference 补齐现有结构，但必须把“未实际取得官方模板”记为风险，并通过下方地基检查；不得改用相近生成器冒充 electron-vite。

官方依据：

- [electron-vite Getting Started](https://electron-vite.org/guide/)
- [create-electron](https://github.com/alex8088/quick-start/tree/master/packages/create-electron)
- [electron-vite HMR and Hot Reloading](https://electron-vite.org/guide/hmr-and-hot-reloading)

## 标准目录与进程边界

优先沿用官方约定：

```text
src/
  main/index.ts
  preload/index.ts
  renderer/index.html
  renderer/src/
electron.vite.config.ts
package.json
```

已有仓库可以保留等价自定义目录，但必须在配置中只有一个入口定义，并向地基检查脚本传入自定义路径。

| 进程 | 职责 |
| --- | --- |
| main | 窗口、系统能力、本地文件、环境变量密钥、API/IPC 实现 |
| preload | 通过 `contextBridge` 暴露最小、具名、可类型化的 bridge |
| renderer | UI 与交互；不直接访问 Node 私密能力 |

官方模板是依赖与目录起点，不代表自动满足本项目安全基线。合入时显式设置 `contextIsolation: true` 和 `sandbox: true`，不启用 `nodeIntegration: true`；如果模板自带 `sandbox: false`，先收窄 preload API 并验证 sandbox 模式，不保留该关闭项来绕过问题。preload 路径必须指向实际构建产物；ESM/CJS 格式由当前模板、`package.json` 和 electron-vite 输出共同决定，不凭旧示例猜扩展名。

## Dev 脚本与窗口加载

main/preload 需要热重载时使用：

```json
{
  "scripts": {
    "dev": "electron-vite dev --watch",
    "build": "electron-vite build",
    "start": "electron-vite preview"
  }
}
```

也可以在 `electron.vite.config.ts` 为 main/preload 配置 `build.watch`。不要只写 `electron-vite dev` 却声称 main/preload 会自动重启。

开发态 renderer 使用 electron-vite 注入的 URL：

```ts
if (!app.isPackaged && process.env.ELECTRON_RENDERER_URL) {
  mainWindow.loadURL(process.env.ELECTRON_RENDERER_URL)
} else {
  mainWindow.loadFile(path.join(__dirname, '../renderer/index.html'))
}
```

禁止硬编码 `localhost:5173`、开发态加载源码 HTML，或混用其它模板的环境变量名。

## 业务实现前的地基门禁

先运行静态检查：

```bash
python3 .agents/skills/project-work/scripts/validate_electron_foundation.py --root .
```

Windows PowerShell：

```powershell
python .agents/skills/project-work/scripts/validate_electron_foundation.py --root .
```

自定义入口使用 `--main`、`--preload`、`--renderer-html`。检查失败时先修脚手架、锁文件、安全选项或入口，不继续业务实现。

随后只做一次真实地基 smoke：

1. 启动 `npm run dev`，窗口可见且 renderer 非白屏。
2. 确认 preload bridge 存在，并完成一次不含隐私数据的 IPC 往返。
3. 修改 renderer 可见文本，确认 HMR。
4. 修改 preload，确认重建并刷新 renderer。
5. 修改 main 的无风险可观察值，确认 app 自动重启且没有残留多进程。
6. 恢复临时 smoke 改动，再进入业务实现。

地基 smoke 失败时保留错误输出并修 Adapter；不要通过关闭 sandbox、改用另一套 Vite/Electron 插件或把临时调试逻辑留在生产代码中绕过。

## 状态机与动态验证

出现 IPC、持久化、休眠/唤醒、退出确认、取消/重试或并发保存时，在 bridge 与共享类型冻结后、UI 大规模实现前使用 `interaction-flow-review`。至少确定：

- renderer、main 和 storage 各自拥有的状态；
- 命令、事件与响应的唯一通道；
- 弹层互斥和关闭后的焦点；
- 取消是否真正取消，或仅忽略 late result；
- 保存中退出、休眠和重复提交的语义。

业务开发中只跑受影响测试和局部 smoke。集成收口时再按同一顺序完整运行一次：

```text
入口可见 → preload bridge → IPC → 核心交互 → acceptance viewport → 退出保护
```

截图和自动点击使用测试侧 Playwright、CDP 或当前环境浏览器能力，证据写入 acceptance 指定目录；不要为了截图在生产 main 中增加环境变量分支、自动点击或自动退出逻辑。

## API Key、日志与交付

- Key 只在 main 或安全存储侧读取；renderer 不持有 Key。
- main/preload 的 IPC、storage、第三方调用按 [logging-and-debugging.md](logging-and-debugging.md) 留脱敏 enter/success/fail。
- MVP 最终说明实际包管理器、`npm run dev`、窗口入口、配置方式、地基检查、单元/集成检查和真实 Electron smoke 结果。
- main 热重载会重启应用并丢失未持久化状态；测试退出保护时不要把残留进程当作通过。
