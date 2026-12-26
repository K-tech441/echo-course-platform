import Mathlib.MeasureTheory.Measure.Typeclasses.SFinite

/-!
# Absolute continuity and measurable a.e. equality

Family file for units: U025, U026.
Local beta-trim proof scripts (namespace `BetaTrim`).
-/

open MeasureTheory
open scoped ENNReal

namespace BetaTrim

variable {α β : Type*}

-- Prerequisite copies (primary declarations live in their family files).
-- U001 prerequisite copy (Measure.trim)
noncomputable
def measureTrim {m m0 : MeasurableSpace α} (μ : @Measure α m0) (hm : m ≤ m0) : @Measure α m :=
  @OuterMeasure.toMeasure α m μ.toOuterMeasure (hm.trans (le_toOuterMeasure_caratheodory μ))

-- U005 prerequisite copy (trim_measurableSet_eq)
theorem trim_measurableSet_eq {m m0 : MeasurableSpace α} {μ : @Measure α m0} {s : Set α}
    (hm : m ≤ m0) (hs : @MeasurableSet α m s) : measureTrim μ hm s = μ s := by
  rw [measureTrim, toMeasure_apply (ms := m) (m := μ.toOuterMeasure) (h := _) hs,
    Measure.coe_toOuterMeasure]

-- U025 · 绝对连续性在限制下保持 · source Measure.AbsolutelyContinuous.trim (line 149)
theorem Measure.AbsolutelyContinuous.trim {m m0 : MeasurableSpace α} {μ ν : @Measure α m0}
    (hμν : μ ≪ ν) (hm : m ≤ m0) : measureTrim μ hm ≪ measureTrim ν hm := by
  refine Measure.AbsolutelyContinuous.mk (fun s hs hsν => ?_)
  rw [trim_measurableSet_eq hm hs] at hsν ⊢
  exact hμν hsν

-- U026 · 可测函数在限制测度下几乎处处相等 · source _root_.ae_eq_trim_of_measurable (line 155)
theorem ae_eq_trim_of_measurable {α β : Type*} {m m0 : MeasurableSpace α}
    {μ : @Measure α m0} [MeasurableSpace β] [MeasurableEq β] (hm : m ≤ m0) {f g : α → β}
    (hf : @Measurable α β m _ f) (hg : @Measurable α β m _ g) (hfg : f =ᵐ[μ] g) :
    f =ᵐ[measureTrim μ hm] g := by
  have hmeas : @MeasurableSet α m { x | f x ≠ g x } :=
    (measurableSet_eq_fun hf hg).compl
  have h0 : μ { x | f x ≠ g x } = 0 := hfg
  have htrim : measureTrim μ hm { x | f x ≠ g x } = 0 := by
    rwa [trim_measurableSet_eq hm hmeas]
  exact htrim

end BetaTrim
