# full statement inventory

module: `Mathlib.MeasureTheory.Measure.Dirac.Def`

| ID | source name | kind | line | statement |
|---|---|---|---|---|
| U001 | `dirac` | def | 30 | 设 α 为类型，α 上给定可测空间结构，其可测集族记为 $\mathcal{M}$；a 为 α 中的点。令 $\delta_a^{\mathrm{out}}$ 为 α 上的 Dirac 外测度：对 α 的任意子集 t，当 a ∈ t 时 $\delta_a^{\mathrm{out}}(t)$ = 1，当 a ∉ t 时 $\delta_a^{\mathrm{out}}(t)$ = 0。Dirac 测度 $\delta_a$ 定义为 $\delta_a^{\mathrm{out}}$ 沿 $\mathcal{M}$ 的诱导测度；构造所需条件——$\mathcal{M}$ 中每个集合都满足 $\delta_a^{\mathrm{out}}$ 的卡拉泰奥多里判据——自动成立。于是 $\delta_a$ 是 α 上关于 $\mathcal{M}$ 的测度，且对每个 $\mathcal{M}$-可测集 u 有 $\delta_a(u)$ = $\delta_a^{\mathrm{out}}(u)$。 |
| U002 | `instMeasureSpacePUnit` | instance | 32 | 在单元素类型 PUnit 上，沿用其已有的可测空间结构，并以 Dirac 测度 $\delta_{\mathrm{PUnit.unit}}$ 作为测度，得到 PUnit 上的测度空间结构；这是 PUnit 的规范测度空间实例。 |
| U003 | `le_dirac_apply` | theorem | 35 | 设 s 为 α 的子集，a 为 α 中的点。记 $\mathbf{1}_s$ 为 s 的指示函数：在 s 上取 1，在 s 外取 0。则 $\mathbf{1}_s$(a) ≤ $\delta_a(s)$。 |
| U004 | `dirac_apply'` | theorem | 39 | 设 s 为 α 中 $\mathcal{M}$-可测的集合，a 为 α 中的点。则 $\delta_a(s)$ = $\mathbf{1}_s$(a)。 |
| U005 | `dirac_apply_eq_zero_or_one` | theorem | 42 | 设 s 为 α 的任意子集，a 为 α 中的点。则 $\delta_a(s)$ = 0 或 $\delta_a(s)$ = 1；这里不要求 s 可测。 |
| U006 | `dirac_apply_ne_zero_iff_eq_one` | theorem | 50 | 设 s 为 α 的任意子集，a 为 α 中的点。则 $\delta_a(s)$ ≠ 0 当且仅当 $\delta_a(s)$ = 1。 |
| U007 | `dirac_apply_ne_one_iff_eq_zero` | theorem | 56 | 设 s 为 α 的任意子集，a 为 α 中的点。则 $\delta_a(s)$ ≠ 1 当且仅当 $\delta_a(s)$ = 0。 |
| U008 | `dirac_apply_of_mem` | theorem | 62 | 设 s 为 α 的子集，a 为 α 中的点。若 a ∈ s，则 $\delta_a(s)$ = 1。 |
| U009 | `dirac_real_apply_of_mem` | theorem | 69 | 设 s 为 α 的子集，a 为 α 中的点，$\delta_a^{\mathbb{R}}$ 表示 $\delta_a$ 的实值版本。若 a ∈ s，则 $\delta_a^{\mathbb{R}}$(s) = 1。 |
| U010 | `dirac_apply` | theorem | 73 | 设 α 上每个单点集都是 $\mathcal{M}$-可测集。设 s 为 α 的任意子集，a 为 α 中的点。则 $\delta_a(s)$ = $\mathbf{1}_s$(a)：s 含 a 时取值为 1，不含 a 时取值为 0。 |
| U011 | `dirac_real_apply` | theorem | 82 | 设 α 上每个单点集都是 $\mathcal{M}$-可测集，$\delta_a^{\mathbb{R}}$ 表示 $\delta_a$ 的实值版本。设 s 为 α 的任意子集，a 为 α 中的点。则 $\delta_a^{\mathbb{R}}$(s) = $\mathbf{1}_s$(a)。 |
| U012 | `dirac_ne_zero` | lemma | 87 | 设 a 为 α 中的点。则 $\delta_a$ 不是零测度，即 $\delta_a$ ≠ 0；这里 0 表示 α 上恒取 0 的零测度。 |