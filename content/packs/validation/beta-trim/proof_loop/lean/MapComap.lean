import Mathlib.MeasureTheory.Measure.Typeclasses.SFinite

/-!
# Pushforward, comap σ-algebra and a.e. transport

Family file for units: U008, U009, U010.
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

-- U008 · 推前与拉回 σ-代数上的限制可交换 · source map_trim_comap (line 64)
theorem map_trim_comap {m0 : MeasurableSpace α} {mβ : MeasurableSpace β} {μ : @Measure α m0}
    {f : α → β} (hf : Measurable[m0, mβ] f) :
    @Measure.map α β (mβ.comap f) mβ f (measureTrim μ hf.comap_le) =
      @Measure.map α β m0 mβ f μ := by
  ext s hs
  rw [Measure.map_apply hf hs, Measure.map_apply _ hs, trim_measurableSet_eq]
  · exact ⟨s, hs, rfl⟩
  · exact Measurable.of_comap_le le_rfl

-- U009 · 拉回集上的限制测度等于推前测度 · source trim_comap_apply (line 71)
theorem trim_comap_apply {m0 : MeasurableSpace α} {mβ : MeasurableSpace β} {μ : @Measure α m0}
    {f : α → β} (hf : Measurable[m0, mβ] f) {s : Set β} (hs : @MeasurableSet β mβ s) :
    measureTrim μ hf.comap_le (f ⁻¹' s) = @Measure.map α β m0 mβ f μ s := by
  rw [← map_trim_comap hf, Measure.map_apply (Measurable.of_comap_le le_rfl) hs]

-- U010 · 推前测度与限制测度的几乎处处等价 · source ae_map_iff_ae_trim (line 75)
theorem ae_map_iff_ae_trim {m0 : MeasurableSpace α} {mβ : MeasurableSpace β} {μ : @Measure α m0}
    {f : α → β} (hf : Measurable[m0, mβ] f) {p : β → Prop}
    (hp : @MeasurableSet β mβ { x | p x }) :
    (∀ᵐ y ∂(@Measure.map α β m0 mβ f μ), p y) ↔
      ∀ᵐ x ∂(measureTrim μ hf.comap_le), p (f x) := by
  rw [← map_trim_comap hf, ae_map_iff (Measurable.of_comap_le le_rfl).aemeasurable hp]

end BetaTrim
