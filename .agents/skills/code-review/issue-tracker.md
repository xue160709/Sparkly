# 本地规格来源

本仓规格**只**走本地 `changes/` 与 `prd/`，不使用远程 issue tracker。

## 规格事实源

| 用途 | 路径 |
| --- | --- |
| 当前变更合同与完成定义 | `changes/{active,deferred}/<change-id>/product.md` |
| 设计方案与结构不变量（`DI-*`） | `changes/{active,deferred}/<change-id>/design.md` |
| 可观察规则与验收契约（`AC-*`） | `changes/{active,deferred}/<change-id>/ExampleMapping.md`（按需存在） |
| 变更执行任务与映射 | `changes/{active,deferred}/<change-id>/TODO.md` |
| 模块现状产品说明与设计 | `prd/<模块>/README.md`、`design.md`、`technical.md` |
| 产品硬边界与领域决策 | 根目录 `GUARDRAILS.md`、`docs/adr/` |

## 定位相关规格

按优先级读取（读到足以覆盖本次 diff 的合同即可，不必全读）：

1. 用户显式给出的路径。
2. 分支名、提交信息或 diff 关联的 change → 读取对应 `changes/{active,deferred}/<change-id>/` 下的 `product.md`、`design.md`、`ExampleMapping.md`（如有）与 `TODO.md`；并按需对照受影响的 `prd/<模块>/README.md`。
3. 无匹配 change（如 `QUICK_PATCH` 或纯模块维护）→ 读取受影响模块的 `prd/<模块>/README.md`、`design.md` 与 `GUARDRAILS.md`。
4. 若仍无，再试 `docs/`、`specs/` 下与分支名或功能匹配的文件。

## 与 Spec 轴的衔接

`code-review` 识别规格来源时：

1. 读用户传入路径。
2. 按上表在 `changes/`、`prd/` 等匹配。
3. 都没有则询问用户；用户确认无规格则 Spec 轴跳过。
