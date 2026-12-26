import Mathlib.MeasureTheory.Measure.Typeclasses.SFinite

/-!
# Basic evaluation of measure restriction

Family file for units: U001, U002, U003, U004, U005, U006, U007, U011.
Local beta-trim proof scripts (namespace `BetaTrim`).
-/

open MeasureTheory
open scoped ENNReal

namespace BetaTrim

variable {α β : Type*}

-- U001 · 测度到子 σ-代数的限制 · source Measure.trim (line 36)
noncomputable
def measureTrim {m m0 : MeasurableSpace α} (μ : @Measure α m0) (hm : m ≤ m0) : @Measure α m :=
  @OuterMeasure.toMeasure α m μ.toOuterMeasure (hm.trans (le_toOuterMeasure_caratheodory μ))

-- U002 · 限制到原 σ-代数等于自身 · source trim_eq_self (line 40)
theorem trim_eq_self [MeasurableSpace α] {μ : Measure α} : measureTrim μ le_rfl = μ := by
  refine Measure.ext fun s hs => ?_
  rw [measureTrim, toMeasure_apply (m := μ.toOuterMeasure) (h := _) hs,
    Measure.coe_toOuterMeasure]

-- U003 · 限制测度的外测度等于外测度的限制 · source toOuterMeasure_trim_eq_trim_toOuterMeasure (line 45)
theorem toOuterMeasure_trim_eq_trim_toOuterMeasure {m m0 : MeasurableSpace α}
    (μ : @Measure α m0) (hm : m ≤ m0) :
    @Measure.toOuterMeasure α m (measureTrim μ hm) = @OuterMeasure.trim α m μ.toOuterMeasure := by
  rw [measureTrim, toMeasure_toOuterMeasure (ms := m)]

-- U004 · 零测度的限制 · source zero_trim (line 50)
theorem zero_trim {m m0 : MeasurableSpace α} (hm : m ≤ m0) :
    measureTrim (0 : @Measure α m0) hm = (0 : @Measure α m) := by
  simp [measureTrim, @OuterMeasure.toMeasure_zero _ m]

-- U005 · 限制测度在可测集上的取值 · source trim_measurableSet_eq (line 53)
theorem trim_measurableSet_eq {m m0 : MeasurableSpace α} {μ : @Measure α m0} {s : Set α}
    (hm : m ≤ m0) (hs : @MeasurableSet α m s) : measureTrim μ hm s = μ s := by
  rw [measureTrim, toMeasure_apply (ms := m) (m := μ.toOuterMeasure) (h := _) hs,
    Measure.coe_toOuterMeasure]

-- U006 · 原测度不超过限制测度 · source le_trim (line 56)
theorem le_trim {m m0 : MeasurableSpace α} {μ : @Measure α m0} {s : Set α}
    (hm : m ≤ m0) : μ s ≤ measureTrim μ hm s := by
  rw [measureTrim]
  exact @le_toMeasure_apply _ m _ _ _

-- U007 · 限制测度是恒等映射的推前 · source trim_eq_map (line 60)
theorem trim_eq_map {m m0 : MeasurableSpace α} {μ : @Measure α m0} (hm : m ≤ m0) :
    measureTrim μ hm = @Measure.map α α m0 m id μ := by
  refine @Measure.ext α m _ _ (fun s hs => ?_)
  rw [Measure.map_apply (measurable_id'' hm) hs, trim_measurableSet_eq hm hs, Set.preimage_id]

-- U011 · 限制与测度加法可交换 · source trim_add (line 80)
theorem trim_add {m m0 : MeasurableSpace α} {μ ν : @Measure α m0} (hm : m ≤ m0) :
    measureTrim (μ + ν) hm = measureTrim μ hm + measureTrim ν hm :=
  @Measure.ext α m _ _ (fun s hs => by simp [trim_measurableSet_eq hm hs])

end BetaTrim
