import Mathlib.MeasureTheory.Measure.OuterMeasure

/-!
# BetaOuterMeasure: readable local proof scripts

Source module: `Mathlib.MeasureTheory.Measure.OuterMeasure`
(`Mathlib/MeasureTheory/Measure/OuterMeasure.lean`, 72 lines).

Every source declaration group of that module is rewritten below in the local
namespace `BetaOuterMeasure`, with the *same formal statement* as the source
declaration and a readable proof script.  This file is self-contained: the only
module it imports is the source module.

Local naming convention:
* `OuterMeasure.toMeasure`             ↦ `BetaOuterMeasure.toMeasure`
* `le_toOuterMeasure_caratheodory`     ↦ `BetaOuterMeasure.le_toOuterMeasure_caratheodory`
* `toMeasure_toOuterMeasure`          ↦ `BetaOuterMeasure.toMeasure_toOuterMeasure`
* `toMeasure_apply`                   ↦ `BetaOuterMeasure.toMeasure_apply`
* `le_toMeasure_apply`                ↦ `BetaOuterMeasure.le_toMeasure_apply`
* `toMeasure_apply₀`                  ↦ `BetaOuterMeasure.toMeasure_apply₀`
* `toOuterMeasure_toMeasure`          ↦ `BetaOuterMeasure.toOuterMeasure_toMeasure`
* `boundedBy_measure`                 ↦ `BetaOuterMeasure.boundedBy_measure`
-/

open MeasureTheory

namespace BetaOuterMeasure

variable {α : Type*} [ms : MeasurableSpace α] {s t : Set α}

/-! ## U001 · `OuterMeasure.toMeasure` (source line 32)

Construct a measure from an outer measure whose Carathéodory σ-algebra contains
the given measurable-space structure. -/

noncomputable def toMeasure (m : OuterMeasure α) (h : ms ≤ m.caratheodory) : Measure α :=
  Measure.ofMeasurable (fun s _ => m s) m.empty fun _f hf hd =>
    m.iUnion_eq_of_caratheodory (fun i => h _ (hf i)) hd

/-! ## U002 · `le_toOuterMeasure_caratheodory` (source line 37)

Every measurable set of `ms` is Carathéodory-measurable for the outer measure
induced by a measure `μ`. -/

theorem le_toOuterMeasure_caratheodory (μ : Measure α) : ms ≤ μ.toOuterMeasure.caratheodory :=
  fun _s hs _t => (measure_inter_add_sdiff _ hs).symm

/-! ## U003 · `toMeasure_toOuterMeasure` (source line 41)

The outer measure underlying the constructed measure is the trimmed outer
measure of `m`. -/

theorem toMeasure_toOuterMeasure (m : OuterMeasure α) (h : ms ≤ m.caratheodory) :
    (toMeasure m h).toOuterMeasure = m.trim :=
  rfl

/-! ## U004 · `toMeasure_apply` (source line 46)

On a measurable set, the constructed measure agrees with the original outer
measure. -/

theorem toMeasure_apply (m : OuterMeasure α) (h : ms ≤ m.caratheodory) {s : Set α}
    (hs : MeasurableSet s) : toMeasure m h s = m s :=
  m.trim_eq hs

/-! ## U005 · `le_toMeasure_apply` (source line 50)

The original outer measure of any set is bounded above by the value of the
constructed measure. -/

theorem le_toMeasure_apply (m : OuterMeasure α) (h : ms ≤ m.caratheodory) (s : Set α) :
    m s ≤ toMeasure m h s :=
  m.le_trim s

/-! ## U006 · `toMeasure_apply₀` (source line 54)

A set which is null-measurable for the constructed measure is also assigned the
same value by the original outer measure. -/

theorem toMeasure_apply₀ (m : OuterMeasure α) (h : ms ≤ m.caratheodory) {s : Set α}
    (hs : NullMeasurableSet s (toMeasure m h)) : toMeasure m h s = m s := by
  refine le_antisymm ?_ (le_toMeasure_apply _ _ _)
  rcases hs.exists_measurable_subset_ae_eq with ⟨t, hts, htm, heq⟩
  calc
    toMeasure m h s = toMeasure m h t := measure_congr heq.symm
    _ = m t := toMeasure_apply m h htm
    _ ≤ m s := m.mono hts

/-! ## U007 · `toOuterMeasure_toMeasure` (source line 64)

Constructing a measure from the outer measure of a measure recovers the
measure itself. -/

theorem toOuterMeasure_toMeasure {μ : Measure α} :
    toMeasure μ.toOuterMeasure (le_toOuterMeasure_caratheodory μ) = μ :=
  Measure.ext fun _s => μ.toOuterMeasure.trim_eq

/-! ## U008 · `boundedBy_measure` (source line 69)

The maximal outer measure bounded by a measure's set function is the outer
measure induced by that measure. -/

theorem boundedBy_measure (μ : Measure α) : OuterMeasure.boundedBy μ = μ.toOuterMeasure :=
  μ.toOuterMeasure.boundedBy_eq_self

end BetaOuterMeasure
