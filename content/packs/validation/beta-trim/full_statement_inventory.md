# full statement inventory

module: `Mathlib.MeasureTheory.Measure.Trim`

| ID | source name | kind | line | statement |
|---|---|---|---|---|
| U001 | `Measure.trim` | def | 36 | 设 α 为集合，$\mathcal{M}$⊆$\mathcal{M}_0$ 为 α 上的两个 σ-代数，μ 为 (α,$\mathcal{M}_0$) 上的测度。μ 到 $\mathcal{M}$ 的限制测度 $\mu\upharpoonright\mathcal{M}$ 定义为：把 μ 的外测度 $\mu^{\mathrm{out}}$ 限制到 $\mathcal{M}$ 后，按 Carathéodory 方式构造出的测度。 |
| U002 | `trim_eq_self` | theorem | 40 | 设 α 为集合，$\mathcal{M}_0$ 为 α 上的 σ-代数，μ 为 (α,$\mathcal{M}_0$) 上的测度。则 μ 到 $\mathcal{M}_0$ 的限制测度就是 μ 本身：$\mu\upharpoonright\mathcal{M}_0$=μ。 |
| U003 | `toOuterMeasure_trim_eq_trim_toOuterMeasure` | theorem | 45 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$。$\mu\upharpoonright\mathcal{M}$ 所对应的外测度等于 μ 的外测度限制到 $\mathcal{M}$： $(\mu\upharpoonright\mathcal{M})^{\mathrm{out}}$=$(\mu^{\mathrm{out}})\upharpoonright\mathcal{M}$。 |
| U004 | `zero_trim` | theorem | 50 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$。零测度限制到 $\mathcal{M}$ 仍为零测度：0↾$\mathcal{M}$=0。 |
| U005 | `trim_measurableSet_eq` | theorem | 53 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，s 是 $\mathcal{M}$-可测集。则 ($\mu\upharpoonright\mathcal{M}$)(s)=μ(s)。 |
| U006 | `le_trim` | theorem | 56 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，s⊆α 任意。则 μ(s)≤($\mu\upharpoonright\mathcal{M}$)(s)。 |
| U007 | `trim_eq_map` | theorem | 60 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$。$\mu\upharpoonright\mathcal{M}$ 等于把 μ 沿恒等映射 id:(α,$\mathcal{M}_0$)→(α,$\mathcal{M}$) 推前所得的测度：$\mu\upharpoonright\mathcal{M}$=$\mathrm{id}_*\mu$。 |
| U008 | `map_trim_comap` | lemma | 64 | 设 f:(α,$\mathcal{M}_0$)→(β,$\mathcal{N}$) 可测，记 $f^{-1}\mathcal{N}$ 为 f 的拉回 σ-代数。则 $f_*(\mu\upharpoonright(f^{-1}\mathcal{N}))$=$f_*$μ。 |
| U009 | `trim_comap_apply` | lemma | 71 | 设 f:(α,$\mathcal{M}_0$)→(β,$\mathcal{N}$) 可测，s∈$\mathcal{N}$。则 ($\mu\upharpoonright(f^{-1}\mathcal{N})$)($f^{-1}s$)=($f_*$μ)(s)。 |
| U010 | `ae_map_iff_ae_trim` | lemma | 75 | 设 f:(α,$\mathcal{M}_0$)→(β,$\mathcal{N}$) 可测，p 为 β 上的性质且 {y:p(y)}∈$\mathcal{N}$。则 p 关于 $f_*$μ 几乎处处成立，当且仅当 p∘f 关于 $\mu\upharpoonright(f^{-1}\mathcal{N})$ 几乎处处成立。 |
| U011 | `trim_add` | lemma | 80 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，μ,ν 为 (α,$\mathcal{M}_0$) 上的测度。则 (μ+ν)↾$\mathcal{M}$=$\mu\upharpoonright\mathcal{M}$+ν↾$\mathcal{M}$。 |
| U012 | `measure_eq_zero_of_trim_eq_zero` | theorem | 83 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，s⊆α 任意。若 ($\mu\upharpoonright\mathcal{M}$)(s)=0，则 μ(s)=0。 |
| U013 | `measure_trim_toMeasurable_eq_zero` | theorem | 86 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，s⊆α 且 ($\mu\upharpoonright\mathcal{M}$)(s)=0。记 T(s) 为 s 关于 $\mu\upharpoonright\mathcal{M}$ 的可测包，则 μ(T(s))=0。 |
| U014 | `ae_of_ae_trim` | theorem | 90 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，P 为 α 上的性质。若 P 关于 $\mu\upharpoonright\mathcal{M}$ 几乎处处成立，则 P 关于 μ 几乎处处成立。 |
| U015 | `ae_eq_of_ae_eq_trim` | theorem | 94 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，E 为任意集合，f₁,f₂:α→E。若 f₁=f₂ 关于 $\mu\upharpoonright\mathcal{M}$ 几乎处处成立，则关于 μ 几乎处处成立。 |
| U016 | `ae_le_of_ae_le_trim` | theorem | 98 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，E 赋有偏序 ≤，f₁,f₂:α→E。若 f₁≤f₂ 关于 $\mu\upharpoonright\mathcal{M}$ 几乎处处成立，则关于 μ 几乎处处成立。 |
| U017 | `trim_trim` | theorem | 102 | 设 $\mathcal{M}_1$⊆$\mathcal{M}_2$⊆$\mathcal{M}_0$。则 ($\mu\upharpoonright\mathcal{M}_2$)↾$\mathcal{M}_1$=$\mu\upharpoonright\mathcal{M}$₁。 |
| U018 | `restrict_trim` | theorem | 108 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，s 是 $\mathcal{M}$-可测集。则 ($\mu\upharpoonright\mathcal{M}$)\|_s=($\mu\|_s$)↾$\mathcal{M}$。 |
| U019 | `measure_spanningSets_trim_lt_top` | theorem | 115 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，$\mu\upharpoonright\mathcal{M}$ 是 σ-有限的。记 $A_n$ 为 $\mu\upharpoonright\mathcal{M}$ 的标准 σ-有限覆盖列。则对每个 n，μ($A_n$)<∞。 |
| U020 | `anonymous instance: IsFiniteMeasure (μ.restrict (spanningSets (μ.trim hm) n))` | instance | 120 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，$\mu\upharpoonright\mathcal{M}$ 是 σ-有限的，$A_n$ 为其标准覆盖列。则对每个 n，$\mu\|_{A_n}$ 是有限测度。 |
| U021 | `isFiniteMeasure_trim` | instance | 124 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$。若 μ 是有限测度，则 $\mu\upharpoonright\mathcal{M}$ 是有限测度。 |
| U022 | `sigmaFiniteTrim_mono` | theorem | 129 | 设 $\mathcal{M}_2$⊆$\mathcal{M}$⊆$\mathcal{M}_0$。若 $\mu\upharpoonright\mathcal{M}_2$ 是 σ-有限的，则 $\mu\upharpoonright\mathcal{M}$ 是 σ-有限的。 |
| U023 | `SigmaFinite.of_trim` | theorem | 138 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$。若 $\mu\upharpoonright\mathcal{M}$ 是 σ-有限的，则 μ 是 σ-有限的。 |
| U024 | `sigmaFinite_trim_bot_iff` | theorem | 143 | 设 μ 为 α 上相对于 $\mathcal{M}_0$ 的测度，⊥ 为 α 上的平凡 σ-代数。则 μ↾⊥ 是 σ-有限的，当且仅当 μ 是有限测度。 |
| U025 | `Measure.AbsolutelyContinuous.trim` | lemma | 149 | 设 $\mathcal{M}$⊆$\mathcal{M}_0$，μ,ν 为 (α,$\mathcal{M}_0$) 上的测度。若 μ≪ν，则 $\mu\upharpoonright\mathcal{M}$≪ν↾$\mathcal{M}$。 |
| U026 | `_root_.ae_eq_trim_of_measurable` | theorem | 155 | 设 (β,$\mathcal{N}$) 为可测空间且对角线 $\Delta_\beta$ 可测，$\mathcal{M}$⊆$\mathcal{M}_0$，f,g:(α,$\mathcal{M}$)→(β,$\mathcal{N}$) 可测。若 f=g 关于 μ 几乎处处成立，则 f=g 关于 $\mu\upharpoonright\mathcal{M}$ 几乎处处成立。 |