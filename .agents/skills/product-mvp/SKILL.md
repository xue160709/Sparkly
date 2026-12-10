---
name: product-mvp
description: "从零起步、仓库尚无产品基线（无 prd/、无产品 change、无产品代码）时用户带来新产品想法时使用：「我有个想法」「从零做个 X」「第一版做多少」「MVP 怎么切」。最多六问收敛首版范围，配齐设计系统、mockup 与技术底座后生成可开发的首版 change。"
---

# Product MVP：从零想法到可开发的第一版

> 模式：`DECIDE`；可读用户输入与材料、已确认边界、Demo Pack 摘要。
> 写入：active change 的 `exploration.md` §1 与 §11（契约见 `../product-discovery/references/exploration-contract.md`）、`product.md` 正文草稿、`design.md` 草稿；首建根目录 `design-system/DESIGN.md`。不建 change 容器、不碰 `product.md` frontmatter，不写 `prd/`、`USER_PROFILE.md`、`GUARDRAILS.md`、`mockup.html` 或业务代码。
> 证据：用户原话与已选答案是用户事实；成形稿、模块评分、画像素材与技术底座是 `E3`/`E5`（词表 `.agents/docs/evidence-levels.md`），确认前不是产品事实。
> 确认：范围在确认点 1、mockup 在确认点 2 由用户确认；签字（`aligned_at`）由 `product-spec` 单写。

## 定位

把一个从零的想法做成**首版 change**：第一版做什么、不做什么，做成网页还是插件，长什么样，先搭什么后做什么。签字后 `project-work` 照 TODO 开发即可，不需要自己选框架、拆模块或补视觉决策。

首版 change 和普通 change 用同一套容器与状态机，区别只在内容更厚：多了设计系统、mockup、技术底座与首版实施顺序。没有根目录 `prd.md`：用户看到的「第一版产品说明」就是 `product.md`；`prd/` 在首个 change 归档后由 `update-prd` 投影出来。

## 进入与改道

**进入：**

- 仓库没有 `prd/`，`changes/` 的 `active/`、`deferred/`、`archive/` 里没有产品 change，也没有产品代码（空仓库或只有脚手架），用户带来一个产品想法；
- 用户唤起本 Skill 但还没有想法 → 按 [references/idea-inspiration.md](references/idea-inspiration.md) 展示 5 个例子，等用户挑一个或自述。

**改道：**

- 已有产品基线（`prd/`、产品 change 或产品代码）上的新想法、新功能 → `product-discovery`；
- 只想聊聊、挑毛病、不急着定 → `product-thinking-partner`，聊出方向后回到本 Skill；
- 方向本身拿不准（判据见第二步）→ `intent-decision`，锁定后回到本 Skill；
- 只划不做的边界 → `product-guardrails`；
- 首版已签字、要求开发 → `project-work`。

## 流程总览

```text
① 吸收材料、评估六维 → ② 只追问缺的（≤6 题）→ ③ shaper 成形 + reviewer 评审
→ ④ 建 change、写产品说明 →【确认点 1：只做 X、不做 Y】
→ ⑤ 设计系统（参考图 / 默认风格 / 跳过）→ ⑥ product-design 出 mockup →【确认点 2：看 mockup】
→ ⑦ 技术底座 + 设计系统工程章节 + 首版实施顺序 → ⑧ 签字，交 project-work
```

每次向用户收口前（如确认点 1、确认点 2、签字摘要前）合并调用一次 `change-report` 更新 `view.html`（change 建好之前除外，单轮连续多步写入不重复中间重绘）。

## 第一步：吸收材料，评估六维

按 [references/question-strategy.md](references/question-strategy.md) 吸收用户文本、附件、图片、接口文档与 Demo 信号，把工具形态、目标用户、使用场景、核心痛点、MVP 功能、交互流程六维各标为 `已充分 | 不够具体 | 缺失 | 冲突`。提到关键词不等于充分，具体到能排除相近方向才算。

检查根目录 `API文档/` 是否存在，结合用户材料与候选核心功能查看文件名，并按需读取相关接口及鉴权文档；用户提供的接口材料也纳入检查。按 [references/tech-foundation.md](references/tech-foundation.md) 做首轮能力匹配，记录来源指针、能力限制和未知，带入成形评审、范围确认与 mockup 设计。功能收敛后复查匹配；发现会改变范围或可见交互的限制，在相应确认点前呈现，未确认的能力不当作已支持。无需外部接口或目录缺失时记录判断，不能因文档存在就默认接入全部服务。

## 第二步：只追问缺的维度

- 按 `question-strategy.md` 每次只问当前最影响第一版边界的一个维度：恰好四个选项，推荐项放第一个并标「推荐」写一句理由，题干先用白话解释术语。环境有支持四选一与自定义输入的提问工具就用，不支持时用文本题，不为迁就工具改题意。
- 正式澄清题（含反向校准题）合计最多六道；信息够了立即停，六维全部已充分时一道不问。工具形态（网页、桌面软件还是浏览器插件）必须在这一步锁定，后面的设计系统、mockup 与框架都依赖它。
- 每答一题重评全部维度，记下问题、答案与未选项（未选项是降权弱信号，不是禁令），第四步一并写入 §1。
- **方向拿不准时改道 `intent-decision`**：工具形态、目标用户或核心痛点出现两个以上互斥终局——用户答「都要」「不知道」，或答案互相冲突且选错难回退。改道前先请 `product-spec` 建 change（把第四步第 1 项提前），让 `intent-decision` 照常把锁定结果写进 §2；它的探针不占六问预算。MVP 功能和交互流程拿不准不改道，那正是本 Skill 要收敛的。

## 第三步：成形与独立评审

1. 组 MVP Context Pack：用户材料摘要、六维充分度、已问题与答案、未选答案降权信号、`GUARDRAILS.md` 已确认条目与本轮 Boundary Pack 摘要（显式边界和未选弱信号分开）、Demo Pack 摘要（如有）。
2. 调用 `mvp-shaper` 出成形稿（模型与推理档位按 `AGENTS.md`「产品/业务方案」行）。
3. 把 Context Pack 与完整成形稿交给 `mvp-reviewer` 独立评审（按 `AGENTS.md`「独立审查」行选模型与档位），两者不共用 context。
4. 裁决「否」：按必改问题让 `mvp-shaper` 修一次后重审；需要用户补信息时带着唯一最关键澄清点回第二步（仍受六题预算约束，预算用完则记为未决问题）。最多两轮，仍为「否」时停下，把关键分歧交给用户。
5. 无 subagent 工具时主会话依次按两份 agent 定义降级执行，并在 §11 标注「降级：同一 context 成形与评审」。

## 第四步：建 change，写产品说明（确认点 1）

1. 请 `product-spec` 执行 `INIT_EXPLORING`，建 `product` 型 change（`chg-YYYYMMDD-mvp-<slug>`；第二步已因改道建过则复用）。这一步对用户无感，不单独汇报。
2. 按 [references/product-architecture-prompt.md](references/product-architecture-prompt.md) 写入：

   | 内容 | 落点 |
   | --- | --- |
   | 原话、六问问答与未选项（每题一行，格式见下） | `exploration.md` §1 |
   | 六维充分度终评、模块优先级 1–5 分表、暂不做清单（含理由）、画像素材、reviewer 裁决与轮次 | `exploration.md` §11 |
   | 产品名称与一句话定位、工具形态、目标与非目标、场景故事、核心功能 MVP（2–4 条）、暂不做、完成定义、未决问题 `Q-xxx` | `product.md` 正文草稿（第一版产品说明） |
   | 交互流程、ASCII 流程图、关键界面表 | `design.md` 草稿（流程图唯一落点） |

   §1 的「用户确认」段先逐题记录追问过程，每题一行，不只写汇总：

   ```text
   - Q1 工具形态｜题干：…｜选中：A 网站，优先桌面｜未选：B 移动网站 / C 桌面软件 / D 浏览器插件
   - Q2 目标用户｜题干：…｜自定义：「用户原话」｜未选：A … / B … / C … / D …
   ```

   未选项是第二步说的降权弱信号，后续模块评分要能回溯到这里。

3. **确认点 1**：用一句话复述「第一版只做 X，不做 Y，做成 <工具形态>」，请用户确认、修改或继续砍；替换核心用户、放宽已确认边界时单独点明影响。`product-spec` 建档轮要问的 `verify_policy` 并入这一轮，一行带过，推荐「做完直接归档」（`none`）；它是 change 的归档方式，不是产品问题，不写进 `product.md` 的未决问题，用户答复后由 `product-spec` 写进 frontmatter。范围没确认前不进入第五步。

## 第五步：设计系统

确认点 1 通过后问一次（四选一，推荐项置首）：

- 按产品类型生成一套默认风格（推荐：没有图时也让 mockup 与开发有统一基线）；
- 我上传一张参考图；
- 我描述想要的风格；
- 跳过，不要设计系统。

按 [references/design-system-prompt.md](references/design-system-prompt.md) 生成视觉部分，给用户看风格摘要，确认后写入根目录 `design-system/DESIGN.md`。已存在时只比较不覆盖；跳过时在 §11 记一行。

## 第六步：调用 product-design 出 mockup（确认点 2）

1. 调用 `product-design`，模式 `DESIGN_PROPOSAL`，告知这是首版：输入为 `product.md`、`design.md`、`design-system/DESIGN.md`（如有）与 §11 画像素材；无 `prd/` 与代码，跳过复用图；默认出 1 份 mockup。
2. `product-design` 负责写 `exploration.md` §6、change 目录 `mockup.html`，并把页面、主旅程与关键状态（默认、空、加载、成功、出错）整理进 `design.md`。本 Skill 不自己画 mockup。
3. **确认点 2**：请用户在 `view.html` 看 mockup。要改就再调 `product-design` 修订；改动触及范围（新增或砍掉核心功能）时回到确认点 1 重新确认 `product.md`。纯后端或无界面的产品跳过本步，在 §11 记一行。

## 第七步：技术底座

按 [references/tech-foundation.md](references/tech-foundation.md) 调用 `architecture-planner`（恒调用）、`api-integration-planner`（有外部接口时）、`ui-interaction-planner`（有界面时），把技术底座、外部接口、页面状态补全与首版实施顺序写进 `design.md`，并按 [references/DESIGN-SYSTEM-TEMPLATE.md](references/DESIGN-SYSTEM-TEMPLATE.md) 给设计系统追加工程章节。用户看不见的内容放在 mockup 之后，mockup 修改不会连带返工。

## 第八步：签字与交接

1. 在 `view.html` 给出签字前摘要：第一版范围、mockup、设计系统、技术底座（框架 + 模块数）；有外部接口时列出功能对应的服务、主要限制和未决问题，并指向 `design.md` 的接口方案。
2. 用户签字后请 `product-spec` 写 `aligned_at`；它在同一事务中按 §11 画像素材与 `../product-spec/references/user-profile-template.md` 落根目录 `USER_PROFILE.md`，并按 `design.md`「首版实施顺序」生成 `TODO.md` 初始项。用户明确确认的不做边界交 `product-guardrails`；未选项不升级成 Guardrail。
3. 开发交给 `project-work`，按 TODO 从脚手架开始。首个 change 归档时 `product-spec` 触发 `update-prd` 的 `AS_BUILT_SYNC`，`prd/` 从那时才有。

## 第一版切多小：判据

- 能用一句话说清「第一版只做 X，不做 Y」。
- 核心价值闭环（用户输入 → 系统处理 → 用户得到 → 回流/沉淀）一句话能讲完。
- 核心功能 2–4 条，都是动词型可落地能力，都在 4 分及以上；不为凑数加入 3 分及以下模块。
- 外部数据来源与第三方依赖最多 1–2 类，选最稳定、最容易获取的；其余在暂不做清单里有理由。
- 暂不做清单非空，每条有理由；想法里提到但没进第一版的东西都在里面。
- 目标用户能排除相近人群；场景含触发时刻、打开原因、核心动作、得到结果。
- ASCII 流程图 2–4 个分组，从真实入口开始，只画 4 分及以上模块。
- mockup 只画第一版核心功能，没有暂不做清单里的东西。
- 首版实施顺序每一步都能对应到核心功能或共享地基，没有范围外的任务。

回放样例与预期见 [evals/cases.md](evals/cases.md)。

## 本 Skill 不做

- 不建 change 容器、不改 frontmatter、不写 `aligned_at` 或 `TODO.md`（归 `product-spec`）；
- 不自己画 mockup（归 `product-design`）；
- 不写 `prd/`、根目录 `prd.md`，不做 `BOOTSTRAP`（归 `update-prd`）；
- 不写代码、不装依赖、不搭脚手架（归 `project-work`）；
- 不把未选答案、模型推断写成已确认边界；不引入超出用户材料与已选答案的新产品方向。

## 自检

- [ ] 已确认仓库无产品基线，否则已改道 `product-discovery`。
- [ ] 只问了不充分的维度，正式澄清题 ≤ 6，每题四选一且推荐项置首带理由；工具形态已锁定。
- [ ] 方向互斥时已改道 `intent-decision`，没有用六问硬选方向。
- [ ] `mvp-shaper` 成形与 `mvp-reviewer` 评审分开执行（或已标注降级）。
- [ ] 确认点 1 已过：用户确认了「只做 X、不做 Y、做成 <工具形态>」。
- [ ] 设计系统已生成并写入根目录 `design-system/DESIGN.md`，或用户明确跳过。
- [ ] mockup 由 `product-design` 产出，确认点 2 已过（或无界面已记录）。
- [ ] 技术底座、页面状态补全与首版实施顺序已写进 `design.md`；设计系统工程章节已补。
- [ ] 已按候选功能检查本地与用户提供的接口资料，能力限制在范围或 mockup 确认前呈现；每个首版外部接口都有可追溯方案，影响核心功能或实现的未知已解决。
- [ ] 「第一版切多小」判据全部满足，或未满足项已作为 `Q-xxx` 交用户。
- [ ] 签字由 `product-spec` 完成，`USER_PROFILE.md` 与 `TODO.md` 已生成。

## 渐进披露

- 六维充分度、追问优先级与选项写法：[references/question-strategy.md](references/question-strategy.md)
- 没有想法时的灵感示例：[references/idea-inspiration.md](references/idea-inspiration.md)
- 成形稿压缩成产品说明与 design.md 草稿：[references/product-architecture-prompt.md](references/product-architecture-prompt.md)
- 设计系统视觉部分：[references/design-system-prompt.md](references/design-system-prompt.md)；工程章节：[references/DESIGN-SYSTEM-TEMPLATE.md](references/DESIGN-SYSTEM-TEMPLATE.md)
- 技术底座与首版实施顺序：[references/tech-foundation.md](references/tech-foundation.md)
- 画像模板（由 `product-spec` 使用）：`../product-spec/references/user-profile-template.md`
- 子代理：`.agents/agents/mvp-shaper.toml`、`mvp-reviewer.toml`、`architecture-planner.toml`、`api-integration-planner.toml`、`ui-interaction-planner.toml`
- 回放样例：[evals/cases.md](evals/cases.md)
