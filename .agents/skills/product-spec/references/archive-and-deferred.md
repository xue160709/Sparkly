# 归档、`deferred/` 台账与核销细则

仅在 change 收工离开 `active/`、进入 `changes/deferred/`，或收到 `project-verify` 批量核销结果时读取。

## 核心规则

- **目录即台账**：「有没有欠账」=「`changes/deferred/` 空不空」，不额外维护台账文件。记账单位是整个 change 目录；欠账元数据（`impl_commit` / `verify_debt` / `deferred_at`）写在该 change 自己的 `product.md` frontmatter。
- **核销 = 再移动一次**：`project-verify` 入口二批量核销全部通过后，由 `product-spec` 先在 `changes/deferred/<id>/` 内改 frontmatter（`status` 升 `verified`、`verify_debt` 置 `none`、写 `verify_commit`），再把整个目录移入 `changes/archive/<year>/<id>/`。部分通过时目录留在 `deferred/`，仅更新 `verify_debt`。两次目录移动均由 `product-spec` 单写执行（⟵ 边界2）。
- **`archive/` 恒只读**（⟵ 边界6）：一切 frontmatter 与 `TODO.md` 指针更新必须在移入 `archive/` 之前完成，进入 `archive/` 即终态。已进 `archive/` 的 change 若事后想补验，新建验收型 change 引用旧 change，不开回迁路径。
- **PRD 同步时机**：change 离开 `active/` 时触发 `update-prd` 的 `AS_BUILT_SYNC` 一次（归档即同步）；后续从 `deferred/` 核销移入 `archive/` 时不重复触发同步，PRD 不挂证据标注，验证状态看 `deferred/` 与 change `status`。
- **`INDEX.md` 行只随两次目录移动更新**：离开 `active/` 更新一次（显示成色与落点，如 `— delivered (revision N, 欠账 AC-XXX-001)`，链接指向 `deferred/<id>/`）；移入 `archive/` 更新一次（改落点与成色）。部分核销期间不刷新 `INDEX.md`，欠账实况以 `deferred/` 目录与 frontmatter `verify_debt` 为准。
- **清账是手动入口，不设自动刹车**：不因「里程碑 / 发布 / 交付」语句自动拦截；用户主动说「清账」时调用 `project-verify` 入口二批量核销。平时欠账不设上限；用户明确带账发布时如实放行。
