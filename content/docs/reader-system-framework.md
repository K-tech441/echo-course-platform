# Reader / System Framework (draft)

目标：把已经可用的 beta 事实基底接到已有的 Echo 课件与课程系统上，而不是再造一套平行的前端/路线图系统。

## 1. 分层

```text
L0 源码 / Lean 环境
      Mathlib source, declarations, types, proofs

L1 beta fact base
      packs/validation/beta-*/
      units.json, Lean files, coverage/compile/type-check/audit reports

L2 Echo lecture layer
      base.json / teach.json / lecture.json / lecture.html
      existing echo/lecture_html.py (semantic HTML + KaTeX)

L3 system layer
      course.json
      modules.json (module DAG)
      progress / catalog / roadmap
      question/selection anchor registry
```

关键原则：

- **L1 是事实基底**：声明、Lean proof、类型检查、audit 的权威来源；
- **L2 是读者层**：MNL、卡片、链接、KaTeX、语义 HTML；
- **L3 是系统层**：module 选择、依赖、进度、路线图；
- 不让前端显示状态反向冒充事实基底正确性。

## 2. 现有 Echo 组件

已有系统应优先复用：

```text
echo/course.py          课程 intake / learner profile / area.modules
echo/module_graph.py    module DAG / import 先修 / topo
echo/lecture_html.py    semantic HTML + KaTeX
echo/lecture_merge.py   base + teach → lecture
echo/cli.py             course / module-graph / lecture-html 命令
```

因此系统层不重新设计：

```text
beta pack
  → adapter → base/teach 或扩展的 lecture IR
  → echo lecture_html
  → reader
```

module 路线图：

```text
course.json area.modules
  → module_graph.py（import DAG）
  → 人工/概念层的 reader roadmap（可选）
```

## 3. Module catalog / progress

每个 module 一条记录（由 pack 报告和 Echo 状态聚合，不手填）：

```json
{
  "module": "Mathlib.MeasureTheory.Measure.Dirac.Def",
  "pack": "packs/validation/beta-dirac-def",
  "declarations": 12,
  "stages": {
    "statement_inventory": "done",
    "architecture": "done",
    "lean_proofs": "done",
    "mnl_proofs": "done",
    "audit": "done",
    "editorial": "todo",
    "preview": "todo"
  },
  "compile_ok": true,
  "type_check_ok": true,
  "dependencies": ["Mathlib.MeasureTheory.Measure..."],
  "blockers": []
}
```

必须区分：

```text
fact status:
  coverage / compile / type-check / audit

reader status:
  MNL editor pass / cross-links / KaTeX preview / human review

system status:
  module graph position / prerequisite / assigned course
```

## 4. Reader layer

- KaTeX：Echo `lecture_html.py` 已经使用本地 KaTeX；
- beta `preview.html` 也需要本地 KaTeX（`preview_assets/katex`/`assets/katex`）；
- 统一生成器之后，不应每个 pack 自己维护一份 preview 逻辑；
- 卡片需要：
  - unit id；
  - title；
  - statement/context/proof；
  - source line；
  - formal/Lean evidence 折叠区；
  - cross-links（depends_on / used_by）；
  - drafts/warnings 标记。
- MNL 证明的 KaTeX 公式使用 `$...$`/`$$...$$`；代码区保持 `code` 不渲染。
- **写作规范**：MNL 中所有数学对象/公式必须使用 `$...$` 或 `$$...$$` 包裹；禁止裸写 `δ_a^out`、`x_i` 等上下标文本，否则 KaTeX 不会渲染。

## 5. Question / selection anchors

框选提问之前，先把稳定锚点写进数据：

```text
unit_id
block_id / paragraph_id
proof_step_id (if available)
source_span
lean_anchor
```

推荐锚点格式：

```text
module::unit::block
```

例如：

```text
measure::trim::U017::p2
```

问题记录可以先是一个结构化 JSON：

```json
{
  "id": "Q001",
  "selection": "文本片段",
  "anchor": "measure::trim::U017::p2",
  "question": "为什么这里需要有限性假设？",
  "status": "open",
  "answer_anchor": "measure::trim::U017::proof-step-2"
}
```

没有稳定 anchor 之前，不做“选择文本 → 自动定位语义”的功能。

## 6. Roadmap 的建议

先把两个层次分开：

```text
module DAG:
  module import 关系 → 构建/审计顺序

knowledge roadmap:
  数学前置关系 → 读者学习顺序
```

一个 module 不一定等于一节课；一节课也不一定只包含一个 module。  
先用 `course.json` 的 `area.modules` + `module_graph.py` 做 module-level roadmap；概念层路线图以后再加，不要一开始把 module 列表直接当课程目录。

## 7. 建议实施顺序

```text
Phase 1: beta → Echo adapter
  - units.json → base/teach/lecture IR
  - 生成 lecture.html（含 KaTeX）

Phase 2: generic beta preview
  - 统一卡片、MNL、KaTeX、证据折叠
  - 替换/统一 preview.html 与 render_preview.py

Phase 3: catalog + progress
  - 聚合 beta reports + Echo state
  - module-level status dashboard

Phase 4: module roadmap
  - 使用 module_graph.py
  - 补概念层 prerequisites

Phase 5: reader interaction
  - 稳定 anchors
  - 框选/提问 JSON
  - 搜索/问答入口
```

## 7.1 Course layer (implemented)

课程层数据：

```text
courses/index.json          course 索引
courses/measure-theory.json 示例课程：测度论
courses/topology.json       占位课程（演示多课程列表）
```

前端三级导航：

```text
/plugins/echo/                     course.html（课程页）
  ↓ module list
/plugins/echo/module.html?course=...&module=...
  ↓ unit list
/plugins/echo/lesson.html?source=beta&pack=...&unit=...
  ↓ rendered reading
```

API：

```text
/plugins/echo/api/courses
/plugins/echo/api/course?course=measure-theory
/plugins/echo/api/beta/catalog
/plugins/echo/beta/<pack>/units.json
```

课程页从 `catalog.json` 读取 module 的 audit/declaration 状态；unit 列表继续复用
`units.json`。当前 `measure-theory` 是框架示例，module 顺序按 `module_roadmap.json`，
不是最终教学顺序。

课程状态：

```text
learned   = 在 completed_modules 中 → 点亮
available = 所有 prerequisites 已 completed → 蓝色
blocked   = 仍有 prerequisites 未完成 → 灰色
```

`measure-theory.json` 的 `completed_modules` 目前是示例数据（`outermeasure`），
用来验证三种颜色；真实进度应由学习记录/agent 更新。

课程入口：

```text
/plugins/echo/           课程页：课程列表 + 想学点什么？ + module 进度
/plugins/echo/module.html 模块页：unit 列表
```

课程会话与角色分工见 [course-session-architecture.md](course-session-architecture.md)。

“想学点什么？”通过 iframe `postMessage({type:'echo-start-course', topic})`
发送给 DSH Echo client；client 调用当前会话的 `conversation.send()`，把课程 intake
提示交给 agent。agent 可用 `echo_course_create` 立项。

选区提问：

```text
lesson.html --postMessage echo-ask--> client
  → conversation.send (携带 pack/unit/anchor)
  → agent 回答
  → echo_answer(pack, unit, anchor, text)
  → packs/.echo-answer.json
  → lesson.html 轮询 /plugins/echo/api/answer
  → 同一张问题卡内显示回答（KaTeX 渲染）
```

Echo lecture 也挂同一套 `viewer/selection-ask.js`；`lecture.html` 读取
`body[data-pack]` 与 URL `course`，因此：

```text
module 页 → Echo lecture?course=<course>
  → selection-ask.js 读取 course/pack
  → echo-ask 路由到 course.session_id
  → echo_answer 写 .echo-answers/<course>.json
  → lecture 轮询 /api/answer?course=<course>
```

这样滤子理论课程会路由到它自己的 `session_id`，不会落到当前活动会话或另一门课。

## 8. 当前状态

- beta CLI 与事实基底：可用；
- beta-dirac-def：12/12，audit true；
- Echo lecture HTML：已有 KaTeX 能力；
- beta-borel preview：已接本地 KaTeX；
- generic beta preview：`tools/beta_pipeline.py preview <pack>` 已实现（KaTeX、卡片、anchor、选择捕获条、相关 unit 链接）；
- module catalog / module roadmap：`tools/beta_catalog.py` 已实现，生成 `packs/validation/catalog.json` 与 `module_roadmap.json`；
- beta → Echo adapter：`tools/beta_to_echo.py <pack>` 已实现，生成 `echo/base.json`、`teach.json`、`lecture.json`、`lecture.html`；
- legacy DSH Echo 旧课程页已退场：`/plugins/echo/` 现在指向 `/plugins/echo/beta.html`；保留 KaTeX/框选提问，使用 `/plugins/echo/api/beta/catalog` 和 `/plugins/echo/beta/<pack>/...` 路由；`lesson.html` 只读 beta 数据并携带 `source`/`anchor`；
- question UX：已有稳定 anchor + preview selection bar + DSH Beta Reader 框选提问（携带 anchor）；完整问答/搜索 UX 尚未实现。
