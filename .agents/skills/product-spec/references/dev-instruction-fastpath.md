# 开发指令快速通道流程图

`SKILL.md` §开发指令快速通道 的分支全图。四条硬约束写在 `SKILL.md`，本文件只画路径。

```mermaid
flowchart TD
    A[用户说「开发吧」] --> B{active change 有可开工 spec?}
    B -- 有 --> P{verify_policy 已确定?}
    B -- 缺 --> C{是新会话?}
    C -- 是 --> G["问一次：是按 view.html 里的方案开吗？"] --> D
    C -- 否 --> D[写 aligned_at + Planned + 完成定义]
    D --> P
    P -- 未确定 --> Q["一行反问（默认可忽略，与 G 合并为同一轮）：<br/>这个做完直接归档，还是要验收？<br/>默认直接归档。要验收的话，验完再归档 还是 先归档以后再验？"]
    Q -- 忽略 / 直接归档 --> N["none：不写 GWT<br/>做完 → delivered → 归档"]
    Q -- 验完再归档 --> I["blocking：当场写 P0 GWT 驱动 ATDD<br/>做完 → 自动跑本次 AC → verified → 归档"]
    Q -- 先归档以后再验 --> DF["deferred：开工前写 GWT<br/>做完 → delivered + 整目录移入 deferred/<br/>→ 之后批量核销 → 移入 archive"]
    N --> E
    I --> E{design.md 缺失?}
    DF --> E
    E -- 缺 --> F[product-design 快速补齐] --> W[project-work 开工门 → 实现]
    E -- 有 --> W
    P -- 已确定 --> W
```

节点 `G` = 跨会话确认，节点 `Q` = 档位兜底反问；两者同轮出现时合并为一次发问。
