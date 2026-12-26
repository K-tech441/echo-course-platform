module

public import DiracBasic

/-!
# BetaDirac: readable local proof scripts (main API part)

Source module: `Mathlib.MeasureTheory.Measure.Dirac.Def`
(`Mathlib/MeasureTheory/Measure/Dirac/Def.lean`, 90 lines, 12 source declaration groups).

This module continues the local rewriting of the source declarations in the
namespace `BetaDirac` and contains:

* U008–U009 · the value 1 on sets containing the base point (measure and real version);
* U010–U011 · the full characterization by the indicator function when singletons
  are measurable (measure and real version);
* U012 · nonzeroness of the Dirac measure.
-/

@[expose] public section

open Function Set
open MeasureTheory
open scoped ENNReal NNReal

noncomputable section

namespace BetaDirac

variable {α : Type*} [MeasurableSpace α] {s : Set α} {a : α}

/-! ## U008 · `MeasureTheory.Measure.dirac_apply_of_mem` (source lines 61–66)

If `a ∈ s`, then the Dirac measure of `s` is 1. -/

@[simp]
theorem dirac_apply_of_mem {a : α} (h : a ∈ s) : dirac a s = 1 := by
  have : ∀ t : Set α, a ∈ t → t.indicator (1 : α → ℝ≥0∞) a = 1 := fun t ht => indicator_of_mem ht 1
  refine le_antisymm (this univ trivial ▸ ?_) (this s h ▸ le_dirac_apply)
  rw [← dirac_apply' a MeasurableSet.univ]
  exact measure_mono (subset_univ s)

/-! ## U009 · `MeasureTheory.Measure.dirac_real_apply_of_mem` (source lines 68–70)

If `a ∈ s`, then the real-valued Dirac measure of `s` is 1. -/

@[simp]
theorem dirac_real_apply_of_mem {a : α} (h : a ∈ s) : (dirac a).real s = 1 := by
  simp [measureReal_def, h]

/-! ## U010 · `MeasureTheory.Measure.dirac_apply` (source lines 72–79)

When singletons are measurable, the Dirac measure of any set is its indicator
function at `a`. -/

@[simp]
theorem dirac_apply [MeasurableSingletonClass α] (a : α) (s : Set α) :
    dirac a s = s.indicator 1 a := by
  by_cases h : a ∈ s
  · rw [dirac_apply_of_mem h, indicator_of_mem h, Pi.one_apply]
  rw [indicator_of_notMem h, ← nonpos_iff_eq_zero]
  calc
    dirac a s ≤ dirac a {a}ᶜ := measure_mono (subset_compl_comm.1 <| singleton_subset_iff.2 h)
    _ = 0 := by simp [dirac_apply' _ (measurableSet_singleton _).compl]

/-! ## U011 · `MeasureTheory.Measure.dirac_real_apply` (source lines 81–85)

When singletons are measurable, the real-valued Dirac measure of any set is its
indicator function at `a`. -/

@[simp]
theorem dirac_real_apply [MeasurableSingletonClass α] (a : α) (s : Set α) :
    (dirac a).real s = s.indicator 1 a := by
  simp [measureReal_def, Set.indicator]
  split_ifs <;> simp

/-! ## U012 · `MeasureTheory.Measure.dirac_ne_zero` (source lines 87–88)

The Dirac measure is not the zero measure. -/

@[simp]
lemma dirac_ne_zero : dirac a ≠ 0 :=
  fun h ↦ by simpa [h] using dirac_apply_of_mem (mem_univ a)

end BetaDirac
