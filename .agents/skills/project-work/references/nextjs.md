# Next.js 开发参考（project-work）

仅在 `TODO.md` 主框架为 **Next.js** 时读取本文件。

## 栈与结构

- 使用 Next.js **App Router + TypeScript**。
- 新建或补齐首版项目时，Next.js 应用根目录就是仓库根目录：根目录放 `package.json`、锁文件、`app/` 或 `src/app/`、`public/` 与 `next.config.*`；不要默认创建 `web/` 子项目。
- 将设计 token 落地到 `globals.css`、Tailwind 配置或现有样式系统。
- 按 PRD 主路径创建页面、布局、组件和状态逻辑。
- active change TODO 与 Acceptance 主流程触及的交互元素须具备稳定 selector；优先 role/label/accessible name，必要时预埋 `data-testid`，命名与范围见 `../../project-verify/references/selector-and-testid.md`。

## API 与安全

- 需要远程 API 时使用 `app/api/**` Route Handler 或 Server Action 封装；**前端只调用同源接口**，不直连第三方。
- API Key 只从服务端环境变量读取，不写入客户端 bundle。
- 每个 Route Handler 必须有调用日志（见 [logging-and-debugging.md](logging-and-debugging.md)）。

## 常用命令

以项目 `package.json` scripts 为准，常见为：

- `npm run dev` — 本地开发
- `npm run lint` / `npm run test` / 类型检查 — 默认验证
- `npm run build` — 按需生产构建，仅发布/部署或构建产物验证时执行

## 交付说明

- 写明实际启动命令与访问 URL（含端口）。
- 若使用 API Key，先读取 `API文档/如何接入Token.md`，说明 `.env.local` 变量名、Base URL 与配置步骤；默认 SiliconFlow 变量名为 `SILICONFLOW_API_KEY`。

## Dev 刷新

- Renderer 使用 Vite/Next 自带 Fast Refresh；改 Server Component / Route Handler 后通常需刷新页面或重新请求。
