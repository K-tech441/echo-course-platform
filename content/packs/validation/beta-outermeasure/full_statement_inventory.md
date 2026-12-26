# full statement inventory

module: `Mathlib.MeasureTheory.Measure.OuterMeasure`

| ID | source name | kind | line | statement |
|---|---|---|---|---|
| U001 | `OuterMeasure.toMeasure` | def | 32 | 设 α 上给定可测空间结构 $\mathcal{M}$，m 为 α 上的外测度，且假设 h 成立：每个 $\mathcal{M}$-可测集 u 都满足 m 的卡拉泰奥多里判据，即对任意 α 的子集 t 有 m(t) = m(t ∩ u) + m(t \ u)。则可在 (α, $\mathcal{M}$) 上构造一个测度 ν，使得对每个 $\mathcal{M}$-可测集 u 有 ν(u) = m(u)；该构造在可测集上的可数可加性由 m 在卡拉泰奥多里可测集上的可数可加性给出。测度 ν 的底层外测度，是把 m 在 $\mathcal{M}$ 上修正（在可测集上取 m 的值、在任意集合上取可测上覆盖的下确界）后所得的外测度；ν 由 m 与 h 决定。 |
| U002 | `le_toOuterMeasure_caratheodory` | theorem | 37 | 设 μ 为 (α, $\mathcal{M}$) 上的测度，记 $\mu^\star$ 为 μ 诱导的外测度。则每个 $\mathcal{M}$-可测集 u 都是 $\mu^\star$ 的卡拉泰奥多里可测集，即对任意 α 的子集 t 有 $\mu^\star$(t) = $\mu^\star$(t ∩ u) + $\mu^\star$(t \ u)。等价地，$\mathcal{M}$ 包含于 $\mu^\star$ 的卡拉泰奥多里 σ-代数。 |
| U003 | `toMeasure_toOuterMeasure` | theorem | 41 | 设 m 为 α 上的外测度，h 保证每个 $\mathcal{M}$-可测集都是 m 的卡拉泰奥多里可测集，记 ν 为由 m 与 h 构造的测度。则 ν 诱导的外测度等于 m 的 $\mathcal{M}$-修正，即对任意 α 的子集 t 有 $\nu^\star$(t) = inf { m(v) : t ⊆ v，v 为 $\mathcal{M}$-可测集 }；特别地，对 $\mathcal{M}$-可测集 u 有 $\nu^\star$(u) = m(u)。 |
| U004 | `toMeasure_apply` | theorem | 46 | 设 m 为 α 上的外测度，h 保证每个 $\mathcal{M}$-可测集都是 m 的卡拉泰奥多里可测集，u 为 $\mathcal{M}$-可测集。记 ν 为由 m 与 h 构造的测度，则 ν(u) = m(u)。 |
| U005 | `le_toMeasure_apply` | theorem | 50 | 设 m 为 α 上的外测度，h 保证每个 $\mathcal{M}$-可测集都是 m 的卡拉泰奥多里可测集，t 为任意 α 的子集。记 ν 为由 m 与 h 构造的测度，则 m(t) ≤ ν(t)。 |
| U006 | `toMeasure_apply₀` | theorem | 54 | 设 m 为 α 上的外测度，h 保证每个 $\mathcal{M}$-可测集都是 m 的卡拉泰奥多里可测集，s 为 α 的子集。若 s 关于由 m 与 h 构造的测度 ν 是零可测集（即存在 $\mathcal{M}$-可测集 u 使 u ⊆ s 且 u 与 s 只相差一个 ν-零测集），则 ν(s) = m(s)。 |
| U007 | `toOuterMeasure_toMeasure` | theorem | 64 | 设 μ 为 (α, $\mathcal{M}$) 上的测度，m 为 μ 诱导的外测度。则 $\mathcal{M}$ 包含于 m 的卡拉泰奥多里 σ-代数，故可用 m 与这一包含关系在 $\mathcal{M}$ 上构造测度 ν；该测度恰好等于 μ，即 ν = μ。 |
| U008 | `boundedBy_measure` | theorem | 69 | 设 μ 为 (α, $\mathcal{M}$) 上的测度，把 μ 看作集函数 t ↦ μ(t)。在满足 η(t) ≤ μ(t)（对一切 α 的子集 t）的所有外测度 η 中，存在唯一的最大者，记作 B(μ)。则 B(μ) 恰好等于 μ 诱导的外测度 $\mu^\star$。 |