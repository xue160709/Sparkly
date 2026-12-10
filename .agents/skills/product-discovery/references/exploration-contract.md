# exploration.md 章节契约

`changes/active/<id>/exploration.md` 是多写者文件。本契约同时是两件东西：**多写者的隔离机制**（隔离靠章节归属，不靠权限规则）和**汇报页的取材地图**（`change-report` 按节取材）。一份契约解决两件事，不另设第二套约束。

## 格子归属

| 节 | 标题 | 归属 skill | 写入纪律 |
| --- | --- | --- | --- |
| `§1` | 正文 | **当前主 Thread**（见下） | **append-only**：每轮追加决策增量三段 + 原话锚点；只追加不改旧（⟵ 边界6） |
| `§2` | 锁定的维度 | `intent-decision` | 维度锁定结果落表；探针问答过程不留 |
| `§3` | 分叉与淘汰 | `design-proposal-loop` | 比较矩阵 + `stop_reason`；淘汰项压成一行原因保留，不删除 |
| `§4` | 问题与根因 | `product-problem-investigation` | 问题地图与竞争因果模型，带证据等级 |
| `§5` | 用户证据 | `user-perspective-review` | 分级证据（词表见 `.agents/docs/evidence-levels.md`） |
| `§6` | 方案候选与图 | `product-design` | Design Pack 的人读部分；`DI-` 落 `design.md` |
| `§7` | 交互风险 | `interaction-flow-review` | `INFERRED`/`UNTESTED` 类发现的落点（路由表见其 SKILL.md） |
| `§8` | 未知与探针 | `product-discovery` | 未知 / 最便宜的探针 / 能改变什么 |
| `§9` | 收敛结论 | `product-discovery` | 收敛判定与签字记录 |
| `§10` | 思辨产出 | `product-thinking-partner` | 思辨结论，不重复过程 |
| `§11` | MVP 成形 | `product-mvp` | 六维充分度、模块优先级表、暂不做清单、画像素材、评审裁决；只在从零起步的首个 change 中运行 |

未运行的节保留标题，写一行 `_未运行。<原因>_`。节序按 §1–§11 固定，渲染与取材都依赖它。

## §1 写入纪律

- **写入者是当前主 Thread**，不是 `product-discovery` skill——该 skill 未运行时规则仍生效。
- **进入 change 后每轮追加决策增量**（取代逐字全录）：三段式 `用户确认 / 本轮变化 / 仍未决`，每条确认项附 ≤2 句关键原话作 E1 锚点（含情绪、边界、拒绝表达的句子优先）；整段逐字转录不再要求。锚点保住「这条是用户说的、不是模型猜的」这一 E1 价值，增量避免文件退化成聊天备份。存量逐字轮次不迁移（append-only，⟵ 边界6）。
- 膨胀缓解：长 change 在收敛后由 `product-discovery` 在 §9 写摘要，§1 保持 append-only，不压缩、不改旧。
- **不加机检、不加提示**：漏写的轮次不补录，在 §1 末尾写一行「第 N 轮缺」。

## 通用规则

- **各写各节**：只写自己归属的节。发现属于别人节的内容，交给对应 skill 或在自己节内引用，不越界写入。
- **淘汰不是删除**：被淘汰的分叉、被推翻的判断保留原文并标注原因。矛盾的记录本身有信息量。
- **证据等级**：任何可能改变用户选择的产出必须带等级，词表只有 `.agents/docs/evidence-levels.md` 一份。
- **frontmatter**：`exploration.md` frontmatter 只记 `stage` 等本文件事实；change 状态（`status` / `revision` / `aligned_at`）只存在于 `product.md` frontmatter，只有 `product-spec` 能改，其余文件不重复。

## 探索期的 product.md / design.md

`aligned_at` 为空时，`product.md` 正文与 `design.md` 也是多写草稿——每个决策类 skill 把发现直接补进方案本身，不留在记录里等人搬运。两条纪律：

1. 改他人已确认的内容必须标注（`<!-- 改自 <skill>：<原因> -->` 或等价方式），不静默覆盖；
2. 草稿期反复写入不提升 `revision`。

`aligned_at` 写入后回到严格单写：`product.md` 归 `product-spec`，`design.md` 归 `product-design`；非单写者的修改请求转交对应单写者。

## 与汇报页的关系

`view.html` 由 `change-report` 单写。凡在本轮对话中更新过本文件或 change 草稿的流程，在**向用户收口回复前合并调用一次 `change-report`**（单轮内串联多个 skill 写入时不重复中间重绘）。它按本契约的节取材，但汇报不是转录：过程、原始素材、文件级 diff 与 AI 内部状态不进汇报页。
