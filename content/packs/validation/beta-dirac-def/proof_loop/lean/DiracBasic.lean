module

public import Mathlib.MeasureTheory.Measure.Dirac.Def

/-!
# BetaDirac: readable local proof scripts (basic part)

Source module: `Mathlib.MeasureTheory.Measure.Dirac.Def`
(`Mathlib/MeasureTheory/Measure/Dirac/Def.lean`, 90 lines, 12 source declaration groups).

Every source declaration group of that module is rewritten in the local namespace
`BetaDirac`, with the same formal statement as the source declaration and a readable
proof script. This file contains:

* U001 · the definition of the Dirac measure;
* U002 · the canonical `MeasureSpace PUnit` instance;
* U003–U007 · the first API group: the basic inequality, the measurable-set value,
  the 0–1 law, and its two immediate reformulations.
-/

@[expose] public section

open Function Set
open MeasureTheory
open scoped ENNReal NNReal

noncomputable section

namespace BetaDirac

variable {α : Type*} [MeasurableSpace α] {s : Set α} {a : α}

/-! ## U001 · `MeasureTheory.Measure.dirac` (source line 30)

The Dirac measure at `a`: take the Dirac outer measure at `a` and turn it into a
measure by the Carathéodory construction. -/

@[wikidata Q1227387]
def dirac (a : α) : Measure α :=
  (OuterMeasure.dirac a).toMeasure (by simp)

/-! ## U002 · `MeasureTheory.Measure.instMeasureSpacePUnit` (source lines 32–33)

The canonical measure space structure on `PUnit`: keep the existing measurable
space structure and use the Dirac measure at the unique point.  The source
declares this instance anonymously; its Lean environment name is
`MeasureTheory.Measure.instMeasureSpacePUnit`. -/

instance instMeasureSpacePUnit : MeasureSpace PUnit :=
  ⟨dirac PUnit.unit⟩

/-! ## U003 · `MeasureTheory.Measure.le_dirac_apply` (source lines 35–36)

The indicator function of `s` at `a` is bounded above by the value of the Dirac
measure on `s`. -/

theorem le_dirac_apply {a : α} : s.indicator 1 a ≤ dirac a s :=
  OuterMeasure.dirac_apply a s ▸ le_toMeasure_apply _ _ _

/-! ## U004 · `MeasureTheory.Measure.dirac_apply'` (source lines 38–40)

On a measurable set the Dirac measure is computed by the indicator function. -/

@[simp]
theorem dirac_apply' (a : α) (hs : MeasurableSet s) : dirac a s = s.indicator 1 a :=
  toMeasure_apply _ _ hs

/-! ## U005 · `MeasureTheory.Measure.dirac_apply_eq_zero_or_one` (source lines 42–47)

Every set has Dirac measure either 0 or 1 (measurability is not needed). -/

theorem dirac_apply_eq_zero_or_one :
    dirac a s = 0 ∨ dirac a s = 1 := by
  rw [← measure_toMeasurable s, dirac_apply' a (measurableSet_toMeasurable ..), indicator]
  simp only [Pi.one_apply, ite_eq_right_iff, one_ne_zero, imp_false, ite_eq_left_iff, zero_ne_one,
    not_not]
  tauto

/-! ## U006 · `MeasureTheory.Measure.dirac_apply_ne_zero_iff_eq_one` (source lines 49–53)

The 0–1 law, reformulated as: nonzero iff equal to one. -/

@[simp]
theorem dirac_apply_ne_zero_iff_eq_one :
    dirac a s ≠ 0 ↔ dirac a s = 1 where
  mp := dirac_apply_eq_zero_or_one.resolve_left
  mpr := ne_zero_of_eq_one

/-! ## U007 · `MeasureTheory.Measure.dirac_apply_ne_one_iff_eq_zero` (source lines 55–59)

The 0–1 law, reformulated as: not equal to one iff equal to zero. -/

@[simp]
theorem dirac_apply_ne_one_iff_eq_zero :
    dirac a s ≠ 1 ↔ dirac a s = 0 where
  mp := dirac_apply_eq_zero_or_one.resolve_right
  mpr h := h ▸ zero_ne_one

end BetaDirac
