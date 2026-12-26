import Mathlib.MeasureTheory.Measure.Typeclasses.SFinite

/-!
# σ-finiteness and finiteness transfer

Family file for units: U019, U020, U021, U022, U023, U024.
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

-- U002 prerequisite copy (trim_eq_self)
theorem trim_eq_self [MeasurableSpace α] {μ : Measure α} : measureTrim μ le_rfl = μ := by
  refine Measure.ext fun s hs => ?_
  rw [measureTrim, toMeasure_apply (m := μ.toOuterMeasure) (h := _) hs,
    Measure.coe_toOuterMeasure]

-- U005 prerequisite copy (trim_measurableSet_eq)
theorem trim_measurableSet_eq {m m0 : MeasurableSpace α} {μ : @Measure α m0} {s : Set α}
    (hm : m ≤ m0) (hs : @MeasurableSet α m s) : measureTrim μ hm s = μ s := by
  rw [measureTrim, toMeasure_apply (ms := m) (m := μ.toOuterMeasure) (h := _) hs,
    Measure.coe_toOuterMeasure]

-- U006 prerequisite copy (le_trim)
theorem le_trim {m m0 : MeasurableSpace α} {μ : @Measure α m0} {s : Set α}
    (hm : m ≤ m0) : μ s ≤ measureTrim μ hm s := by
  rw [measureTrim]
  exact @le_toMeasure_apply _ m _ _ _

-- U017 prerequisite copy (trim_trim)
theorem trim_trim {m0 : MeasurableSpace α} {μ : @Measure α m0} {m₁ m₂ : MeasurableSpace α}
    {hm₁₂ : m₁ ≤ m₂} {hm₂ : m₂ ≤ m0} :
    measureTrim (measureTrim μ hm₂) hm₁₂ = measureTrim μ (hm₁₂.trans hm₂) := by
  refine @Measure.ext α m₁ _ _ (fun t ht => ?_)
  rw [trim_measurableSet_eq hm₁₂ ht, trim_measurableSet_eq (hm₁₂.trans hm₂) ht,
    trim_measurableSet_eq hm₂ (hm₁₂ t ht)]

-- U019 · σ-有限覆盖列在原测度下有限 · source measure_spanningSets_trim_lt_top (line 115)
theorem measure_spanningSets_trim_lt_top {m m0 : MeasurableSpace α} (hm : m ≤ m0)
    (μ : @Measure α m0) [SigmaFinite (measureTrim μ hm)] (n : ℕ) :
    μ (spanningSets (measureTrim μ hm) n) < ⊤ :=
  (le_trim hm).trans_lt (measure_spanningSets_lt_top (measureTrim μ hm) n)

-- U020 · 覆盖列上原测度的限制为有限测度 · source anonymous instance: IsFiniteMeasure (μ.restrict (spanningSets (μ.trim hm) n)) (line 120)
instance isFiniteMeasure_restrict_spanningSets_trim {m m0 : MeasurableSpace α} (hm : m ≤ m0)
    (μ : @Measure α m0) [SigmaFinite (measureTrim μ hm)] (n : ℕ) :
    IsFiniteMeasure (μ.restrict (spanningSets (measureTrim μ hm) n)) :=
  isFiniteMeasure_restrict.2 (measure_spanningSets_trim_lt_top hm μ n).ne

-- U021 · 有限测度的限制仍有限 · source isFiniteMeasure_trim (line 124)
instance isFiniteMeasure_trim {m m0 : MeasurableSpace α} {μ : @Measure α m0} (hm : m ≤ m0)
    [IsFiniteMeasure μ] : IsFiniteMeasure (measureTrim μ hm) where
  measure_univ_lt_top := by
    rw [trim_measurableSet_eq hm (@MeasurableSet.univ _ m)]
    exact measure_lt_top _ _

-- U022 · σ-有限性沿限制映射的单调性 · source sigmaFiniteTrim_mono (line 129)
theorem sigmaFiniteTrim_mono {m m₂ m0 : MeasurableSpace α} {μ : @Measure α m0} (hm : m ≤ m0)
    (hm₂ : m₂ ≤ m) [SigmaFinite (measureTrim μ (hm₂.trans hm))] :
    SigmaFinite (measureTrim μ hm) := by
  have : SigmaFinite (measureTrim (measureTrim μ hm) hm₂) := by
    rwa [trim_trim]
  exact ⟨⟨
    { set := spanningSets (measureTrim (measureTrim μ hm) hm₂)
      set_mem := fun _ => Set.mem_univ _
      finite := fun i => measure_spanningSets_trim_lt_top hm₂ (measureTrim μ hm) i
      spanning := iUnion_spanningSets _ }⟩⟩

-- U023 · 限制测度 σ-有限蕴含原测度 σ-有限 · source SigmaFinite.of_trim (line 138)
theorem SigmaFinite.of_trim {m m0 : MeasurableSpace α} {μ : @Measure α m0} (hm : m ≤ m0)
    [SigmaFinite (measureTrim μ hm)] : SigmaFinite μ := by
  rw [← trim_eq_self (μ := μ)]
  exact sigmaFiniteTrim_mono le_rfl hm

-- U024 · 限制到平凡 σ-代数的 σ-有限性等价于有限性 · source sigmaFinite_trim_bot_iff (line 143)
theorem sigmaFinite_trim_bot_iff {m0 : MeasurableSpace α} {μ : @Measure α m0} :
    SigmaFinite (measureTrim μ bot_le) ↔ IsFiniteMeasure μ := by
  rw [sigmaFinite_bot_iff]
  refine ⟨fun h => ⟨?_⟩, fun h => ⟨?_⟩⟩ <;> have h_univ := h.measure_univ_lt_top
  · rwa [trim_measurableSet_eq bot_le MeasurableSet.univ] at h_univ
  · rwa [trim_measurableSet_eq bot_le MeasurableSet.univ]

end BetaTrim
