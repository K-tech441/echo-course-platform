# Trim · architecture

Module goal: Restriction of a measure to a sub-σ-algebra

Role counts:

```text
math_core    1
math_api     22
math_support 2
automation   1
plumbing     0
uncertain    0
```

The order respects the type/proof dependency DAG (see `dag.json`). Automation instances stay in the full DAG; they do not occupy separate mathematical sections.

## S1 定义与基本求值

- U001 `Measure.trim` — math_core — 测度到子 σ-代数的限制 (L36)
- U002 `trim_eq_self` — math_api — 限制到原 σ-代数等于自身 (L40)
- U003 `toOuterMeasure_trim_eq_trim_toOuterMeasure` — math_api — 限制测度的外测度等于外测度的限制 (L45)
- U004 `zero_trim` — math_api — 零测度的限制 (L50)
- U005 `trim_measurableSet_eq` — math_api — 限制测度在可测集上的取值 (L53)
- U006 `le_trim` — math_api — 原测度不超过限制测度 (L56)
- U007 `trim_eq_map` — math_api — 限制测度是恒等映射的推前 (L60)
- U011 `trim_add` — math_api — 限制与测度加法可交换 (L80)

## S2 推前、拉回与几乎处处搬运

- U008 `map_trim_comap` — math_api — 推前与拉回 σ-代数上的限制可交换 (L64)
- U009 `trim_comap_apply` — math_api — 拉回集上的限制测度等于推前测度 (L71)
- U010 `ae_map_iff_ae_trim` — math_api — 推前测度与限制测度的几乎处处等价 (L75)

## S3 零测集与几乎处处性质

- U012 `measure_eq_zero_of_trim_eq_zero` — math_api — 限制测度为零蕴含原测度为零 (L83)
- U013 `measure_trim_toMeasurable_eq_zero` — math_support — 零测集的可测包仍为零测集 (L86)
- U014 `ae_of_ae_trim` — math_api — 限制测度上的几乎处处性质可提升到原测度 (L90)
- U015 `ae_eq_of_ae_eq_trim` — math_api — 限制测度上的几乎处处相等可提升到原测度 (L94)
- U016 `ae_le_of_ae_le_trim` — math_api — 限制测度上的几乎处处不等式可提升到原测度 (L98)

## S4 塔性与集合限制

- U017 `trim_trim` — math_api — 三重限制的传递性 (L102)
- U018 `restrict_trim` — math_api — 限制测度与集合限制可交换 (L108)

## S5 σ-有限性与有限性

- U019 `measure_spanningSets_trim_lt_top` — math_support — σ-有限覆盖列在原测度下有限 (L115)
- U020 `anonymous instance: IsFiniteMeasure (μ.restrict (spanningSets (μ.trim hm) n))` — automation — 覆盖列上原测度的限制为有限测度 (L120)
- U021 `isFiniteMeasure_trim` — math_api — 有限测度的限制仍有限 (L124)
- U022 `sigmaFiniteTrim_mono` — math_api — σ-有限性沿限制映射的单调性 (L129)
- U023 `SigmaFinite.of_trim` — math_api — 限制测度 σ-有限蕴含原测度 σ-有限 (L138)
- U024 `sigmaFinite_trim_bot_iff` — math_api — 限制到平凡 σ-代数的 σ-有限性等价于有限性 (L143)

## S6 绝对连续性与可测函数的几乎处处相等

- U025 `Measure.AbsolutelyContinuous.trim` — math_api — 绝对连续性在限制下保持 (L149)
- U026 `_root_.ae_eq_trim_of_measurable` — math_api — 可测函数在限制测度下几乎处处相等 (L155)
