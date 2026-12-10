# 外部 PRD 参考资料安全吸收规则

当用户在仓库根目录或 `demo/` 放置了外部撰写的非标准需求文档（如外来 `prd.md`、需求说明稿）时使用本规则。当前架构不再使用根目录 `prd.md` 作为活跃事实源：在途计划统一落 `changes/active/<change-id>/product.md` 与 `design.md`，产品现状在归档后由 `update-prd` 投影到 `prd/`。

## 吸收流程

1. **只读解析与保护原文**：只读提取外部文档中的目标用户、场景、功能列表、业务规则和接口线索，不直接覆盖或删除用户原文件（⟵ 边界2、边界3）。
2. **归档参考副本**：经用户同意后可将外部原稿归档为 `demo/source-prd.md`（或用户指定的参考路径），避免与标准 `prd/` 物化视图目录混淆。
3. **映射到 Change 容器**：
   - 从零起步项目：交 `product-mvp` 吸收进六维评估，补齐缺失维度后写入首版 change 的 `exploration.md`、`product.md` 与 `design.md` 草稿；
   - 已有基线项目：交 `product-discovery` 与现有 `prd/` 及代码对照增量与冲突，收敛后由 `product-spec` 落入 active change。
4. **确认门禁**：展示提取出的范围、未映射细节及与现有 `GUARDRAILS.md` / Demo Pack 的冲突预览；只有用户明确确认后才由 `product-spec` 签字（`aligned_at`）固化为正式合同（⟵ 边界1、边界4）。
