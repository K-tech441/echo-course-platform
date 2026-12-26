# Beta：Module → Statement Inventory → NL Knowledge

> 状态：实验性方案（beta）。
> 目标不是一次性生成完整讲义，而是把一个 Mathlib module 逆向重建成可核对的数学知识单元。
> 总原则：**先全量记陈述，再筛结构，再翻译，最后规范化。宁滥勿缺，短步前进。**

## 语言政策

- 目标读者：中文读者；
- `statement_nl`、`proof_nl`、解释和笔记使用 **MNL（math natural language）**；
- 数学术语没有公认中译或容易误解时，可保留 English academic name（如 `cthickening`、`ProperSpace`），必要时括注中文；
- formal anchor / Lean name / tactic / rule name 保留英文或代码形式；
- Stage 1 已经写 `statement_nl`；Stage 3 必须写 `proof_nl`，不能只留英文 proof idea。

### MNL：math natural language

这里的 NL 不是“纯自然语言散文”，而是**数学自然语言**：在中文数学叙述中适当引入局部符号、缩写和标准记号，使对象和论断更紧凑、更接近现代数学写作习惯。

允许/鼓励：

- 先引入局部记号，例如“记 $B(x,\varepsilon)$ 为开球”“记 $\delta_s(x)=\inf_{y\in s}d(x,y)$”；
- 使用标准数学符号、公式、量词、上下标和少量约定；
- 在首次出现时给出符号含义，之后用符号压缩表达；
- 用短句连接符号，而不是把每个符号展开成冗长的自然语言。

**数学分隔符规则**：所有数学表达式都必须放进 `$...$`（行内）或 `$$...$$`（独立显示）中；不得在 MNL 正文里裸写 `δ_a^out`、`x_i`、`μ(C_r(s))` 这类带上下标/数学符号的裸文本。KaTeX auto-render 只识别分隔符内的内容。

不允许：

- 把 Lean 标识符（`MeasurableSpace`、`Metric.isOpen_ball`、`tendsto_measure_biInter_gt` 等）混入读者层 prose；
- 用 Lean 的 `@`、`set_option`、tactic 语法代替数学表达；
- 为了“严谨”把每个公式都完整展开而牺牲可读性。

示例：

```text
设 α 是伪度量空间，记 B(x, ε) 为 x 的开球。
则 B(x, ε) 可测。
```

优于：

```text
对任意 x : α 与 ε : ℝ，
MeasurableSet (Metric.ball x ε)。
```

formal anchor 仍另行保留完整 Lean 签名。

## 0. 总体阶段

```text
Stage 0  target contract
Stage 1  full statement inventory（宁滥勿缺，只陈述）
Stage 2  architecture / human-view outline
Stage 3  per-unit NL translation
Stage 4  normalization（Γ 局部化 + 推理显式化）
```

反馈可以回流：

```text
Stage 2 发现遗漏 → 回 Stage 1
Stage 3 发现结构不对 → 回 Stage 2
Stage 4 发现假设/规则缺口 → 回 Stage 1/2
```

不允许“一口气写整个 module 的讲义”。

## Stage 0：target contract

先写清楚：

```text
module:
source path:
目标读者:
目标产物:
- statement inventory only
- statement inventory + architecture
- NL units
- normalized NL units
- Lean-checkable mapping
范围:
- 全部 source declarations
- 或某个 API/lecture 子集
```

本阶段不删除任何候选；范围决定只影响“后面给谁写 NL”，不影响“是否进 full inventory”。

## Stage 1：full statement inventory

### 1.1 单位

节点是 **source declaration group**：

```text
def / theorem / lemma / axiom / opaque
structure / class / inductive
instance（源码中显式出现的）
mutual block
```

不是每一个 environment 生成常量。自动生成的：

```text
Point.mk
Point.rec
Point.x
...
```

附属于 `Point` 这个 source unit，记在 `generated` 字段里。

### 1.2 字段

每个 unit 至少记录：

```json
{
  "id": "U0001",
  "source_name": "...",
  "full_name": "...",
  "kind": "theorem",
  "statement_formal": "...",
  "statement_nl": "...",
  "type": "...",
  "gamma": ["..."],
  "docstring": "...",
  "section": "...",
  "source": "L...",
  "visibility": "public/private/protected",
  "attributes": ["simp", "instance", "..."],
  "generated": ["..."],
  "direct_deps": ["..."],
  "role": "uncertain",
  "notes": "..."
}
```

### 1.3 只写陈述

Stage 1 不写：

- proof 正文；
- tactic；
- proof strategy；
- 完整 NL 证明；
- “作者做了什么”的动机。

Stage 1 写：

- 这个声明是什么；
- 它的**标准数学语言陈述** `statement_nl`；
- 它对应的 formal signature `statement_formal`/`type`（作为精确锚点）；
- 它的 Γ/参数/假设；
- 它依赖谁；
- 它来自哪一行；
- 它公开还是私有。

定义类可以写“定义的内容/字段”；这仍属于陈述，不是证明。

`statement_nl` 不是 Lean 签名复述：要用标准数学术语、量词和依赖关系写清楚“它在说什么”；formal signature 另行保留，防止 NL 模糊。Stage 1 就在做陈述的 NL 化，Stage 3 才做 proof 的 NL 化。

### 1.4 宁滥勿缺

Stage 1 不做重要性筛选：

- helper lemma 也收；
- `@[simp]` 也收；
- `private` 也收（标为 non-public）；
- instance 也收；
- 只标记 `role: uncertain` 或 `candidate`，不删除。

覆盖检查：

```text
source declaration groups ↔ inventory units
```

任何 source declaration group 不在 inventory 中，就是 Stage 1 缺口。

### 1.5 DAG

记录：

```text
type_deps
proof_deps（可后补）
module_deps / imports
```

边必须是有向的依赖边；拓扑序用于后续 architecture。  
不传递展开，直接依赖；需要时再算闭包。

## Stage 2：architecture / human-view

Stage 2 才做筛选和分组。

### 2.1 role

```text
math_core        主定义/主构造
math_api         重要 theorem/性质/兼容性 API
math_support     有数学意义的辅助 lemma
automation       simp/instance/coercion/生成规则
plumbing         纯实现/兼容/包装
generated        自动生成（附属父节点）
uncertain
```

规则：

- `public` 不自动等于 math unit；
- `@[simp]` 不自动等于可删除；它可在 full DAG 中保留；
- `private` 可能是关键 proof support；
- automation 节点在 human-view 折叠，但不从 full DAG 删除。

### 2.2 结构化目录

产物：

```text
module goal
  section
    unit id + title
    unit id + title
```

要求：

- 顺序尊重 type/import DAG；
- 允许一个 API unit 含多个 declaration；
- 允许一个 declaration 分成多个 proof block（后续 Stage 3/4）；
- pure automation/plumbing 不占独立数学节；
- 依赖边保留为 mapping；
- 不写 proof 正文。

## Stage 3：proof loop

Proof 部分不是“直接写最终 NL”，而是一个闭环：

```text
3A proof idea（NL 草稿）
  → 3B readable Lean 形式化（允许 helper lemma）
  → 3C structured extraction（从 Lean 抽取证明结构）
  → 3D 中文 NL proof（按结构化结果回写）
  → 3E 对照/修复
```

### 3A proof idea

先写人类可读的思路草图：

```text
目标
想用的引理/构造
大致证明路线
尚不清楚的 gap
```

允许不完整、允许跳步。它是草稿，不是 final proof。

### 3B readable Lean 形式化

把思路写成可编译 Lean，允许自由引入 helper lemma，但要满足：

- helper lemma 有名字、statement、proof；
- helper lemma 不能是 `sorry`/未证明 `axiom`；
- 尽量使用 `have`、`calc`、`suffices`、具名引理，避免整段不可读的 automation；
- 允许 `simp`/`fun_prop` 等 automation，但必须知道它是 opaque step，并在 structured extraction 中标记；
- 原 target 的 formal statement 必须保持不变；
- 最终 `lake env lean` / `lake build` 通过；
- 不能偷偷加强/弱化 target statement。

```text
readable Lean
  + helper lemmas
  + explicit Γ/binders
  + no sorry / extra axiom
  + compile
```

### 3C structured extraction

不要从 tactic 文本直接自由翻译。从 Lean 声明/proof/InfoTree/环境抽取：

```text
declaration
  Γ / binders
  target statement
  proof steps（have / calc / apply / exact / ...）
  used lemmas
  helper lemmas
  automation / opaque steps
  source anchors
```

产物：

```text
structured/U*.json
```

### 3C-exp：InfoTree / Expr 实验

在做正式结构化之前，先做一个实验，判断完整 elaborated proof term / InfoTree / Expr 是否值得作为 MNL 的结构骨架：

```text
问题：
- tactic 节点的 goalsBefore/goalsAfter 是否能恢复每步的“上文 → 结论”？
- 是否能区分顶层用户步骤与内部辅助节点？
- 过滤后的结构是否比 proof-script-level steps 更有教学价值？
- Expr 级信息是否会淹没语义结构？
```

实验原则：

- 先允许大输出，不预判“大就是没用”；
- 但必须做过滤/统计，报告 step coverage 和噪声来源；
- 只有能稳定提供可读的 premise → rule → conclusion 结构，才把它升为正式骨架；
- 否则保留为辅助证据，主结构仍用 proof-script level。

当前 probe（borelspace-metric 的 U017）：

```text
raw #info_trees output: 5859 lines
[Tactic] nodes:         20
filtered user steps:    9
sorry occurrences:      0
```

大量输出是 Term/Completion/typeclass 元数据；tactic-level 结构本身很少，且带 before/after goals。初步判断：**值得继续做紧凑 extractor，但不能把整棵树直接当结构**；尚未升级为正式骨架。

后来实现了 compact extractor 原型：U017 的 5859 行原始输出被压成 9 个步骤，保留 source span、tactic head、before/after goals；clean probe 中无 `sorry`。term proof 仍需单独 Expr 路径，因此目前仍是实验件，不是最终 structured 格式。

进一步用一个 `ProofStep` schema 同时试填 U001（term proof）与 U017（tactic proof）：

- U001 可表示为两条 derived step：开球是开集、开集可测；
- U017 必须有 `parent`、`subproof`、`goal_before/after`、`automation` 字段；
- `have` 是 cut/subproof，`apply`/`exact` 是消去/项检查，`rw` 是等式替换，
  `filter_upwards`/`convert` 是 derived/automation；
- 同一 schema 可在 macro-step 层覆盖两类 proof，但还不是严格 ND derivation。

详见 `proof_loop/experiments/proofstep_comparison.md`。

### 3D 中文 NL proof

按结构化的 proof steps 生成中文 NL proof：

- 每个 NL 论断对应一个 Lean step / helper lemma / rule instance；
- automation 保留为 opaque step，不假装已经展开；
- 不改变 target statement；
- 未映射的步骤标 `gap`；
- 语言按语言政策：中文标准数学语言，术语可保留 English academic name。

产物：

```text
proof_nl/U*.md
```

### 3E 对照/修复

- NL proof 出现未注册 lemma → 回 3B 增补 helper lemma；
- Lean 编译失败 → 回 3A/3B；
- Lean 成功但 NL 难读 → 调整 helper lemma/结构化分步；
- NL 的 statement 与 Lean target 不一致 → 锁回 Stage 1；
- 不允许把“Lean 成功”当成“NL 忠实”的替代品。

最终保持：

```text
proof_idea_nl → readable Lean → structured steps → proof_nl
```

## Stage 4：normalization

对 Stage 3D 的 NL proof 做最终规范化和审计。

### 4.1 Γ 局部化

- 每个 unit 显式列出变量/假设/typeclass/结构；
- 不继承其他 unit 的 Γ；
- 前 unit 结论通过显式引用/实例化使用；
- `x : A` 与 `x ∈ A` 不混用；
- `Prop` 与 `Type` 不混用；
- Universe 层级必要时显示，否则约定隐藏。

### 4.2 推理显式化

每一步必须属于：

```text
formation
introduction
elimination
computation（定义展开/β/ι）
equality
derived（已注册 lemma/外部 import 的实例）
gap
```

要求：

- 每个 `infer` 有 premises、rule/rule-kind、conclusion；
- 不能用“显然/同理/由上面可得”作为依据；
- 外部 lemma 必须注册/import/临时 import；
- 需要 choice/classical 时显式标记；
- 不能补的步骤保持 gap，不伪造；
- Lean 验证和 NL 映射分别记录，不互相冒充。

最终保持：

```text
NL unit ↔ source declaration ↔ readable Lean ↔ structured steps
```

## Beta finding: proof script → MNL

在重写过的、按数学步骤组织的 Lean proof script 上，直接翻译到 MNL 已经可行且够用：

```text
proof_idea
  → readable rewritten Lean proof script
  → MNL proof
  → normalization / audit
```

这意味着完整 InfoTree/Expr 因果图**不是当前 MNL 产出的前置条件**。InfoTree/Expr 仍是后续增强工具，用于：

- 更深层的 step provenance；
- 自动化步骤的内部依据；
- 更严格的机器辅助结构抽取。

但 beta 的主线可以先把“可读 proof script → MNL”作为稳定通道；不把 InfoTree 抽取当作 gate。

## 产物建议

```text
inventory/
  full_statement_inventory.json
  full_statement_inventory.md
  dag.json

architecture/
  outline.json
  outline.md

units/
  U0001.md
  ...

proof_loop/
  proof_idea/U0001.md
  lean/All.lean
  structured/U0001.json
  proof_nl/U0001.md

normalized/
  U0001.json
  ...

mapping/
  unit_to_source.json
```

## 不做的事

- 不一口气生成整个 module 的讲义；
- 不把 “author actions” 当唯一摘要单位；
- 不把生成常量（`Point.mk`/`Point.rec`）当独立 source unit；
- 不因 `@[simp]`/instance 自动删除 proof 依赖；
- 不把 namespace 当 goal set；
- 不把 public 声明全集直接当人类数学知识全集；
- 不将自然语言输出冒充正确性证明；
- 不把 proof_idea 草稿当成 final proof；
- 不把 “Lean 编译成功” 当成 “NL proof 忠实”；
- 不允许 helper lemma 使用 `sorry`、额外 `axiom` 或偷偷强化 target；
- 不把 structured extraction 换成对 tactic 文本的自由翻译；
- 不在 Stage 1 就要求 proof 完整。

## 最小 beta 验收

```text
1. 每个 source declaration group 都在 inventory 中
2. statement/type/Γ/source 齐全
3. DAG 无缺失直接依赖
4. architecture 顺序与依赖一致
5. 任一 unit 可独立阅读而不是依赖“前面五页”
6. 任何未证/未解释处有 open/gap/uncertain
```
