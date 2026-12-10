# Demo Pack Schema

## 目录

- 顶层合同
- 文件与页面
- 变更与设计系统
- 稳定性与安全

## 顶层合同

`demo/CODENOW_REFERENCE.json` 使用 `schemaVersion: "1.0"`，顶层字段如下：

| 字段 | 含义 |
| --- | --- |
| `schemaVersion` | Schema 版本。 |
| `generatedAt` | UTC ISO-8601 扫描时间。 |
| `demoRoot` | 固定为 `demo`。 |
| `status` | `READY` 或 `BLOCKED`；首次缺目录/空目录不写 manifest。已有 manifest 后删除最后页面仍写 `READY` 删除快照。 |
| `mode` | 有 HTML 时为 `HIGH_FIDELITY_HTML`，否则为 `IMAGE_REFERENCE`。 |
| `files` | 所有受支持文件的相对路径、类型、SHA-256、大小；删除最后文件的快照可为空。 |
| `changeBaselineFiles` / `changeBaselinePages` | 最近一次被 `product-spec`（或兼容旧项目规划流程）明确认领的基线；普通重扫不推进，避免未同步变化被抹掉。 |
| `pages` | HTML 页面或整页图片的稳定页面记录。 |
| `assets` | CSS、JS、字体、普通图片和其它原型资产路径。 |
| `mocks` | mock 文件、顶层结构、字段名和条数；不保存值原文。 |
| `planning` | 从项目规格/change/TODO/test-results 读取的页面规划、固定 viewport 成对截图证据和 mock/API 映射差距。 |
| `visualFingerprint` | 从 CSS/HTML 提取的颜色、字体、间距、圆角、阴影和动效信号。 |
| `designSystem` | 标准文件状态、疑似错名和风格比较。 |
| `changes` | 相对上版的 `ADDED/MODIFIED/REMOVED/RENAMED`。 |
| `warnings` | 大文件、远程依赖、解析失败、敏感模式等可见警告。 |
| `blockingIssues` | 路径安全、错名或设计冲突等阻断项。 |
| `unknowns` | 无法从静态材料可靠判断的产品信息。 |

`scan_demo.py --prepare-pack` 还会在 stdout 的扫描摘要中返回 `preparePack`。它不是第二份事实源，也不写入 manifest；它只保留规划与设计流程（`product-mvp` / `product-design` / `product-spec`）需要的页面组、Route、页面证据、组件/交互/状态、mock schema、视觉指纹、紧凑 planning、UI 证据缺口、设计比较、变化、警告和未知项。`planning` 只投影页面规划状态、required/covered viewport、acceptance 指针和 mock/API 缺字段，不携带截图记录原文或完整映射行；`evidenceGaps` 只报告缺 Route、组件和可见状态，不替规划流程做产品决策。同一非空 Route 的 HTML 与图片归为一个 `pageGroups[]`；同目录恰好一份 HTML 和一张页面图时也作为常见原型导出对合并，多页面目录不猜测配对。HTML 优先成为 canonical `page_id`；若 HTML 文件名只是 `code`/`prototype`，优先采用配对图片经视觉分析得到的业务 Route。`memberPageIds` 与 `evidence` 保留所有原始证据。`project-work` 的 Hash 漂移校验仍读取完整 manifest。

## 文件与页面

文件记录至少包含 `path`、`kind`、`sha256`、`size`、`lastScannedAt`。路径相对仓库根且必须以 `demo/` 开头。

页面记录至少包含：

- `page_id`：稳定 ID。同路径修改时沿用；同 Hash 重命名时沿用。
- `source`、`name`、`suggestedRoute`。
- `links`、`components`、`visibleStates`、`mockSources`。
- `interactions` 与解析到其它页面稳定 ID 的 `transitions`。
- `confidence`：`HIGH`、`MEDIUM` 或 `LOW`。

HTML 静态分析不得执行脚本。组件和状态来自可见 DOM 语义、ID/class/ARIA/data-state 等候选，不等于已确认产品需求。

图片无法由确定性脚本可靠理解时，调用方先用视觉工具检查，再通过 `--analysis-file` 输入白名单 JSON；扫描器只合并页面名称、Route、组件、交互、状态和视觉指纹，不复制任意原文。未提供分析的图片页面必须保持低置信度并给出警告。

视觉分析输入示例：

```json
{
  "pages": {
    "demo/product-screen.png": {
      "name": "工作台",
      "suggestedRoute": "/",
      "components": ["顶部导航", "项目列表"],
      "interactions": [{"type": "button", "label": "新建项目", "result": "打开创建弹窗"}],
      "visibleStates": ["default"],
      "confidence": "MEDIUM",
      "visualFingerprint": {"colors": ["#2563eb"], "densitySignals": ["桌面双栏高密度"]}
    }
  }
}
```

临时 JSON 不作为产品事实源；字段经扫描器白名单和长度限制后合并，目标用户、痛点与范围仍由 `product-mvp` / `product-discovery` 与 `product-spec` 经用户确认后决策。

Mock 只保存结构：JSON 顶层类型、字段名、记录数量；JS mock 只保存文件归类和静态字段候选。不把用户数据值复制进 manifest（⟵ 边界3）。

`planning.pageProgress[].screenshotComparisons` 只接收 `test-results/**/demo-comparison.json`（`schemaVersion: "1.0"`）中的记录。每条记录必须有 `page_id`、`viewport`、`prototype`、`implementation` 与 `result`；两张图片都必须位于 `test-results/`、实际尺寸匹配 viewport 且结果为 `PASS`，该 viewport 才进入 `coveredViewports`。单图、缺文件、尺寸不符、`FAIL/PENDING` 只能是 `SCREENSHOT_PARTIAL`，不能升级为 `SCREENSHOT_EVIDENCE`（⟵ 边界5）。

`planning.apiMappingGaps` 检查接口字段映射六列表（首列用 `page_id`、Route、Demo 页面路径或 mock 路径/文件名明确作用域；其余五列为 UI 字段、Demo mock 字段、API 字段、转换规则和缺失行为，均不得为空；兼容扫描历史项目的旧版根 `prd.md` 映射表，新项目以 active change `design.md` 接口章节为准）。不同页面或 mock 中的同名字段不能互相冒充已映射。

## 变更与设计系统

`changes` 的每个分类都是对象数组：

- `ADDED` / `REMOVED`：`path`、`kind`、`sha256`。
- `MODIFIED`：`path`、旧/新 Hash、`page_id`（如适用）。
- `RENAMED`：`from`、`to`、Hash、稳定 `page_id`（如适用）。

删除最后一个可用 HTML/图片时必须保留上一版稳定 `page_id` 到 `REMOVED` 墓碑并写入新 manifest；下游据此询问“产品功能删除”还是“仅删除参考原型”，不得自动删规格或代码。

普通扫描始终相对 `changeBaselineFiles` 计算，重复扫描不会清除尚未同步的变化。只有 `product-spec` 已成功把本批确认变化落盘至 active change 的 `product.md` / `design.md` / `TODO.md` 后，才运行 `scan_demo.py --ack-changes` 推进基线并清空 `changes`。

设计系统：

- `status`: `MISSING`、`PRESENT`、`MISNAMED_BLOCKED`。
- `comparison`: `NOT_APPLICABLE`、`UNKNOWN`、`COMPATIBLE`、`PARTIAL_DIFFERENCE`、`CONFLICT`。
- `differences` 与 `confidence` 必须可见；证据不足应分类为 `UNKNOWN`，一旦分类为 `CONFLICT` 必须阻断。

## 稳定性与安全

- 排序必须确定：文件、页面、字段和变化按路径/名称排序。
- Hash 使用文件字节的 SHA-256；扫描时间不参与差异判断。
- 任何符号链接均拒绝；不存在通过符号链接“安全指向仓库内”的例外。
- 文本解析设大小上限；超限文件仍记录 Hash，但给出警告且不解析内容。
- 发现 Key/Token/Bearer/Cookie 模式时只记录文件路径与“疑似敏感内容”，绝不记录匹配原文。
