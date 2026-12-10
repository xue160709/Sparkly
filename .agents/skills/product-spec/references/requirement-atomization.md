# 需求原子化：链路、写作口径与 subagent 调用

仅在生成 `userStory.md` / `ExampleMapping.md` 两份产物时读（按需分支）。闸门（红卡硬闸与 ASSUMED 出口）、签字后修订与 TODO 生成恒定适用，写在 `SKILL.md`。

链路与时序（①②按需、③④⑤恒定）：

```text
① 出 userStory.md 草案 → ② 逐个 story 出 ExampleMapping.md 草案
→ ③ 主 Thread 审核、红卡回流 Q-xxx → ④ 红卡清零后写 aligned_at
→ ⑤ 生成 TODO.md 初始项
```

**拆解少而准**：只拆有分歧风险的 story，其余直接写完成定义；例子写到钉死规则为止，不追求覆盖。**产物讲人话**：两份产物正文一律日常语言，GWT 句式与治理黑话不进叙述，卡色与编号仅作行首标记。**术语对用户隐身**：用户面呈现恒为白话「要做的事 / 规则 / 例子 / 待你定的问题」。审核默认走例外式：在 `view.html` 列最不确定的少数条目请用户裁决，其余按 ASSUMED 出口放行；用户可随时要求全表。

### subagent 按需调用

①② 默认由主会话直写草稿；规模大或规则密时才派专职 agent——① `requirement-analyst`、② `qa-acceptance-planner`（模型与推理档位按 `AGENTS.md`「产品/业务方案」行设置）；「一次调用只处理一个 story」同为默认建议——多个 story 之间没有数据依赖，在一条消息里并行发起。调用 ② 时 prompt 自包含携带 `.agents/agents/qa-acceptance-planner.toml` 「输入合同」节所列各项，无内容的项写「无」不留空缺；该节是唯一出处，不在此复制。

② 完成后的审核轮把 `design.md` 规则章节收敛为 `R-<us>.<n>` 编号引用、删除规则正文（收敛不延到 aligned）；此后规则变更只发生在 `ExampleMapping.md`。
