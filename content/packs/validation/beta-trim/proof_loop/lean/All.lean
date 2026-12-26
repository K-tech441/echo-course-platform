import Mathlib.MeasureTheory.Measure.Typeclasses.SFinite

/-!
# BetaTrim: all declarations of Mathlib.MeasureTheory.Measure.Trim

Full source-order bundle of the rewritten local proof scripts (26 source declaration groups).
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

-- U011 · 限制与测度加法可交换 · source trim_add (line 80)
theorem trim_add {m m0 : MeasurableSpace α} {μ ν : @Measure α m0} (hm : m ≤ m0) :
    measureTrim (μ + ν) hm = measureTrim μ hm + measureTrim ν hm :=
  @Measure.ext α m _ _ (fun s hs => by simp [trim_measurableSet_eq hm hs])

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
