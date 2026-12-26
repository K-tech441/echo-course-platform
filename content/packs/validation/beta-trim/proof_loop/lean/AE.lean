import Mathlib.MeasureTheory.Measure.Typeclasses.SFinite

/-!
# Zero sets and almost-everywhere transfer

Family file for units: U012, U013, U014, U015, U016.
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

-- U006 prerequisite copy (le_trim)
theorem le_trim {m m0 : MeasurableSpace α} {μ : @Measure α m0} {s : Set α}
    (hm : m ≤ m0) : μ s ≤ measureTrim μ hm s := by
  rw [measureTrim]
  exact @le_toMeasure_apply _ m _ _ _

-- U012 · 限制测度为零蕴含原测度为零 · source measure_eq_zero_of_trim_eq_zero (line 83)
theorem measure_eq_zero_of_trim_eq_zero {m m0 : MeasurableSpace α} {μ : @Measure α m0} {s : Set α}
    (hm : m ≤ m0) (h : measureTrim μ hm s = 0) : μ s = 0 := by
  have hle : μ s ≤ 0 := by
    calc
      μ s ≤ measureTrim μ hm s := le_trim hm
      _ = 0 := h
  exact le_antisymm hle zero_le

-- U013 · 零测集的可测包仍为零测集 · source measure_trim_toMeasurable_eq_zero (line 86)
theorem measure_trim_toMeasurable_eq_zero {m m0 : MeasurableSpace α} {μ : @Measure α m0}
    {s : Set α} {hm : m ≤ m0} (hs : measureTrim μ hm s = 0) :
    μ (@toMeasurable α m (measureTrim μ hm) s) = 0 := by
  have h' : measureTrim μ hm (@toMeasurable α m (measureTrim μ hm) s) = 0 := by
    rwa [@measure_toMeasurable α m (measureTrim μ hm) s]
  exact measure_eq_zero_of_trim_eq_zero hm h' 

-- U014 · 限制测度上的几乎处处性质可提升到原测度 · source ae_of_ae_trim (line 90)
theorem ae_of_ae_trim {m m0 : MeasurableSpace α} (hm : m ≤ m0) {μ : @Measure α m0}
    {P : α → Prop} (h : ∀ᵐ x ∂(measureTrim μ hm), P x) : ∀ᵐ x ∂μ, P x := by
  have h0 : measureTrim μ hm { x | ¬ P x } = 0 := h
  exact measure_eq_zero_of_trim_eq_zero hm h0

-- U015 · 限制测度上的几乎处处相等可提升到原测度 · source ae_eq_of_ae_eq_trim (line 94)
theorem ae_eq_of_ae_eq_trim {m m0 : MeasurableSpace α} {μ : @Measure α m0} {E : Type*}
    {hm : m ≤ m0} {f₁ f₂ : α → E} (h12 : f₁ =ᵐ[measureTrim μ hm] f₂) : f₁ =ᵐ[μ] f₂ := by
  have h0 : measureTrim μ hm { x | f₁ x ≠ f₂ x } = 0 := h12
  exact measure_eq_zero_of_trim_eq_zero hm h0

-- U016 · 限制测度上的几乎处处不等式可提升到原测度 · source ae_le_of_ae_le_trim (line 98)
theorem ae_le_of_ae_le_trim {m m0 : MeasurableSpace α} {μ : @Measure α m0} {E : Type*}
    [LE E] {hm : m ≤ m0} {f₁ f₂ : α → E}
    (h12 : f₁ ≤ᵐ[measureTrim μ hm] f₂) : f₁ ≤ᵐ[μ] f₂ := by
  have h0 : measureTrim μ hm { x | ¬ f₁ x ≤ f₂ x } = 0 := h12
  exact measure_eq_zero_of_trim_eq_zero hm h0

end BetaTrim
