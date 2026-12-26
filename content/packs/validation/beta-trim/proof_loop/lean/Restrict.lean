import Mathlib.MeasureTheory.Measure.Typeclasses.SFinite

/-!
# Tower property and restriction to a set

Family file for units: U017, U018.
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

-- U017 · 三重限制的传递性 · source trim_trim (line 102)
theorem trim_trim {m0 : MeasurableSpace α} {μ : @Measure α m0} {m₁ m₂ : MeasurableSpace α}
    {hm₁₂ : m₁ ≤ m₂} {hm₂ : m₂ ≤ m0} :
    measureTrim (measureTrim μ hm₂) hm₁₂ = measureTrim μ (hm₁₂.trans hm₂) := by
  refine @Measure.ext α m₁ _ _ (fun t ht => ?_)
  rw [trim_measurableSet_eq hm₁₂ ht, trim_measurableSet_eq (hm₁₂.trans hm₂) ht,
    trim_measurableSet_eq hm₂ (hm₁₂ t ht)]

-- U018 · 限制测度与集合限制可交换 · source restrict_trim (line 108)
theorem restrict_trim {m m0 : MeasurableSpace α} {s : Set α} (hm : m ≤ m0) (μ : @Measure α m0)
    (hs : @MeasurableSet α m s) :
    @Measure.restrict α m (measureTrim μ hm) s = measureTrim (μ.restrict s) hm := by
  refine @Measure.ext α m _ _ (fun t ht => ?_)
  rw [@Measure.restrict_apply α m _ _ _ ht, trim_measurableSet_eq hm ht,
    Measure.restrict_apply (hm t ht),
    trim_measurableSet_eq hm (@MeasurableSet.inter α m t s ht hs)]

end BetaTrim
