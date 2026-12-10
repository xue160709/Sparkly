---
name: sync-demo-prototype
description: "用户要求同步根目录 demo/ 原型参考时使用：「同步一下 demo」「更新原型参考」。安全扫描并比较页面、资产与 Mock，生成或更新 CODENOW_REFERENCE.json，全程不执行 HTML/JS、不访问远程资源。"
---

# Sync Demo Prototype

## 边界

- 只读取仓库根目录 `demo/` 内普通文件；拒绝符号链接、绝对路径、`..` 和解析后逃逸（⟵ 边界3）。
- 不执行 HTML/JS，不访问远程资源，不输出密钥、Token、Cookie 或 mock 值原文（⟵ 边界3）。
- 默认只写 `demo/CODENOW_REFERENCE.json`；传入 `--report` 时额外写可删除、可再生的 `demo/CODENOW_DEMO_REPORT.html`。`--prepare-pack` 只在 stdout 返回给规划/设计调用方（`product-mvp` / `product-design` / `product-spec`）的紧凑视图，不再落一个 JSON 文件。不写 `changes/**`、`USER_PROFILE.md`、`GUARDRAILS.md`、`design-system/DESIGN.md`、`prd/**` 或产品源码（⟵ 边界2）。
- `demo/` 首次不存在或没有可用 HTML/图片时，返回 `ABSENT`/`EMPTY`，不创建目录或 manifest；调用方继续自身的非 Demo 流程。若上一版 manifest 存在而最后一个页面被删除，则仍更新 manifest 并产生带稳定 `page_id` 的 `REMOVED`，不用 `EMPTY` 丢失删除事件。
- Demo Pack 是原型证据，不是产品范围决策（⟵ 边界4）。竞品信号、删除页面、定位变化和设计冲突交还调用方确认（⟵ 边界1）。

## 工作流

以下命令从仓库根目录运行。若当前环境的 Python 启动方式不同，使用可用解释器调用同一脚本；不依赖仓库顶层启动器。

1. 运行扫描：

   ```bash
   python3 .agents/skills/sync-demo-prototype/scripts/scan_demo.py --root .
   ```

   规划与设计流程（`product-mvp` / `product-design` / `product-spec`）默认追加 `--prepare-pack`，直接消费 stdout 的 `preparePack`，不把完整 manifest 塞给 specialist；只有阻断排查或摘要缺字段时才读取完整文件。紧凑视图会把同 Route 的 HTML 与截图合并为一个 canonical 页面组，并投影 planning 与 `evidenceGaps`，供调用方按缺口启用 UI/API specialist；证据缺口不等于产品决策。同目录恰好一份 HTML 和一张页面图时也按常见原型导出对配对，多页面目录不自动合并。所有原始 `page_id`、路径和 Hash 证据仍保留。需要可视化差异、真实规划/契约/截图证据驱动的页面复刻进度、mock/API 映射差距和设计 Token 对比时才追加 `--report`。截图完成度只认 `test-results/**/demo-comparison.json` 中声明的原型/实现成对图片、匹配 viewport 尺寸和 `PASS` 结果；单张图片或仅匹配文件名不能声明完成（⟵ 边界5）。

2. 读取命令输出中的 `status`、`mode`、`changes`、`warnings` 和 `blockingIssues`。manifest 含图片且警告“尚未提供模型视觉分析”时，使用视觉工具逐张查看页面候选；生成临时 JSON 后以 `--analysis-file <path>` 重扫。JSON 只允许 `pages.{demo/路径}.{name,suggestedRoute,components,interactions,visibleStates,confidence,visualFingerprint}`。
3. `status=ABSENT|EMPTY`：停止本 Skill，调用方继续原流程。
4. `status=BLOCKED`：停止写 PRD/设计系统/开发，先处理路径安全、疑似错名设计系统或 `CONFLICT`。
5. `status=READY`：按调用阶段使用 manifest：
   - 产品探索：读取页面、交互、mock schema、视觉指纹和未知项，形成候选材料。
   - `product-spec`：读取页面/Route/状态/API 字段候选和 `changes`，形成经确认的规格或 Demo Delta。
   - `project-work`：先运行 `validate_demo.py --check-current`；Hash 漂移时回到规格同步，不在过期规格上开发。
6. 普通重扫不会清除尚未同步的 `changes`。只有产品规格单写者已成功把本批变化写入所属 PRD/TODO/契约后，才运行 `scan_demo.py --root . --ack-changes` 推进变化基线；失败或只读预览时不得确认。本轮若用过 `--analysis-file`，后续普通重扫和最终 `--ack-changes` 都必须复用同一文件，避免视觉分析被低置信度结果覆盖后再多跑一次。
7. 需要比较任意两个 manifest 时运行：

   ```bash
   python3 .agents/skills/sync-demo-prototype/scripts/diff_demo.py OLD.json NEW.json
   ```

8. 写入后验证：

   ```bash
   python3 .agents/skills/sync-demo-prototype/scripts/validate_demo.py --root . --check-current
   ```

## 调用方必须处理的信号

- `changes.REMOVED`：不自动删除产品范围、TODO、契约或代码（⟵ 边界1、边界3）；询问是删除产品功能还是仅删除参考原型。
- `changes.MODIFIED`：若改变流程、数据语义或 API，交给 `product-discovery`；纯视觉变化可交 `product-design` 与 `product-spec` 在当前 active change 更新设计增量。
- `designSystem.comparison=CONFLICT`：展示三种真实选择，规则见 `references/design-conflict-rules.md`。
- 用户确认选择后，以 `--design-resolution KEEP_EXISTING|ADOPT_DEMO|LOCAL_THEME` 重扫；裁决绑定当前 Demo 页面/样式/图片/字体 Hash 与 DESIGN Hash，任一变化都会自动失效并重新阻断。
- `designSystem.status=MISNAMED_BLOCKED`：不生成第二份设计系统；先处理疑似错名。
- 用户附带的外部非标准 PRD 文档：读取 `references/prd-import-rules.md`，备份原文并展示预览，经用户确认后由 `product-mvp` / `product-spec` 转入 active change 的 `product.md` 与 `design.md`。

## References

- 需要解释/校验 manifest 字段时完整读取 `references/demo-pack-schema.md`。
- 需要导入外部 PRD 时完整读取 `references/prd-import-rules.md`。
- 需要裁决设计差异时完整读取 `references/design-conflict-rules.md`。

## 完成检查

- [ ] 扫描状态可见，缺目录/空目录没有副作用。
- [ ] manifest 通过 `validate_demo.py`，文件 Hash 与当前 Demo 一致。
- [ ] 已建立页面保持 `page_id`；同 Hash 合理重命名识别为 `RENAMED`。
- [ ] 大文件、非法 HTML、远程依赖、敏感模式和未知项没有静默跳过。
- [ ] 调用方没有把 Demo mock 当真实业务数据，也没有绕过设计冲突或删除确认。
