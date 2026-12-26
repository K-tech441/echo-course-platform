import Mathlib.Order.Filter.Basic

/-!
# BetaFilterBasic · Part3 (U117–U175)

Local restatements of the source declarations of `Mathlib.Order.Filter.Basic`
(lines 599–841): principal-filter equations, `Eventually`, `Frequently`.
Every local declaration has the same formal type as its source declaration
(same binders, same universe parameters); proofs are readable rewrites of the
source proofs.
-/

open Function Set Order
open scoped Filter symmDiff

namespace BetaFilterBasic

open Filter

universe u v w x y u_2

variable {α : Type u} {β : Type v} {γ : Type w} {ι : Sort x}
variable {f g : Filter α} {s t : Set α}

/-! ## U117 · `Filter.isCompl_principal` (source line 599) -/

theorem Filter.isCompl_principal (s : Set α) : IsCompl (𝓟 s) (𝓟 sᶜ) :=
  IsCompl.of_eq (by rw [inf_principal, inter_compl_self, principal_empty]) <| by
    rw [sup_principal, union_compl_self, principal_univ]

/-! ## U118 · `Filter.mem_inf_principal'` (source line 603) -/

theorem Filter.mem_inf_principal' {f : Filter α} {s t : Set α} :
    s ∈ f ⊓ 𝓟 t ↔ tᶜ ∪ s ∈ f := by
  simp only [← le_principal_iff, (isCompl_principal s).le_left_iff, disjoint_assoc, inf_principal,
    ← (isCompl_principal (t ∩ sᶜ)).le_right_iff, compl_inter, compl_compl]

/-! ## U119 · `Filter.mem_inf_principal` (source line 607) -/

lemma Filter.mem_inf_principal {f : Filter α} {s t : Set α} :
    s ∈ f ⊓ 𝓟 t ↔ { x | x ∈ t → x ∈ s } ∈ f := by
  simp only [mem_inf_principal', imp_iff_not_or, ofPred_or, compl_def, ofPred_mem_eq]

/-! ## U120 · `Filter.iSup_inf_principal` (source line 610) -/

lemma Filter.iSup_inf_principal (f : ι → Filter α) (s : Set α) :
    ⨆ i, f i ⊓ 𝓟 s = (⨆ i, f i) ⊓ 𝓟 s := by
  ext
  simp only [mem_iSup, mem_inf_principal]

/-! ## U121 · `Filter.inf_principal_eq_bot` (source line 614) -/

theorem Filter.inf_principal_eq_bot {f : Filter α} {s : Set α} :
    f ⊓ 𝓟 s = ⊥ ↔ sᶜ ∈ f := by
  rw [← empty_mem_iff_bot, mem_inf_principal]
  simp only [mem_empty_iff_false, imp_false, compl_def]

/-! ## U122 · `Filter.mem_of_eq_bot` (source line 618) -/

theorem Filter.mem_of_eq_bot {f : Filter α} {s : Set α} (h : f ⊓ 𝓟 sᶜ = ⊥) : s ∈ f := by
  rwa [inf_principal_eq_bot, compl_compl] at h

/-! ## U123 · `Filter.sdiff_mem_inf_principal_compl` (source line 621) -/

theorem Filter.sdiff_mem_inf_principal_compl {f : Filter α} {s : Set α} (hs : s ∈ f)
    (t : Set α) : s \ t ∈ f ⊓ 𝓟 tᶜ :=
  inter_mem_inf hs <| mem_principal_self tᶜ

/-! ## U124 · `Filter.diff_mem_inf_principal_compl` (source line 625) -/

theorem Filter.diff_mem_inf_principal_compl {f : Filter α} {s : Set α} (hs : s ∈ f)
    (t : Set α) : s \ t ∈ f ⊓ 𝓟 tᶜ :=
  Filter.sdiff_mem_inf_principal_compl hs t

/-! ## U125 · `Filter.principal_le_iff` (source line 628) -/

theorem Filter.principal_le_iff {s : Set α} {f : Filter α} : 𝓟 s ≤ f ↔ ∀ V ∈ f, s ⊆ V := by
  simp_rw [le_def, mem_principal]

/-! ## U126 · `Filter.join_mono` (source line 633) -/

theorem Filter.join_mono {f₁ f₂ : Filter (Filter α)} (h : f₁ ≤ f₂) :
    f₁.join ≤ f₂.join :=
  fun _ hs => h hs

/-! ## U127 · `Filter.eventually_iff` (source line 638) -/

theorem Filter.eventually_iff {f : Filter α} {P : α → Prop} :
    (∀ᶠ x in f, P x) ↔ { x | P x } ∈ f :=
  Iff.rfl

/-! ## U128 · `Filter.eventually_mem_set` (source line 641) -/

theorem Filter.eventually_mem_set {s : Set α} {l : Filter α} :
    (∀ᶠ x in l, x ∈ s) ↔ s ∈ l :=
  Iff.rfl

/-! ## U129 · `Filter.ext'` (source line 645) -/

theorem Filter.ext' {f₁ f₂ : Filter α}
    (h : ∀ p : α → Prop, (∀ᶠ x in f₁, p x) ↔ ∀ᶠ x in f₂, p x) : f₁ = f₂ :=
  Filter.ext <| Set.ofPred_bijective.surjective.forall.mpr h

/-! ## U130 · `Filter.Eventually.filter_mono` (source line 649) -/

theorem Filter.Eventually.filter_mono {f₁ f₂ : Filter α} (h : f₁ ≤ f₂) {p : α → Prop}
    (hp : ∀ᶠ x in f₂, p x) : ∀ᶠ x in f₁, p x :=
  h hp

/-! ## U131 · `Filter.eventually_of_mem` (source line 653) -/

theorem Filter.eventually_of_mem {f : Filter α} {P : α → Prop} {U : Set α} (hU : U ∈ f)
    (h : ∀ x ∈ U, P x) : ∀ᶠ x in f, P x :=
  mem_of_superset hU h

/-! ## U132 · `Filter.Eventually.and` (source line 657) -/

theorem Filter.Eventually.and {p q : α → Prop} {f : Filter α} :
    Filter.Eventually p f → Filter.Eventually q f → ∀ᶠ x in f, p x ∧ q x :=
  inter_mem

/-! ## U133 · `Filter.eventually_true` (source line 661) -/

theorem Filter.eventually_true (f : Filter α) : ∀ᶠ x in f, True :=
  univ_mem

/-! ## U134 · `Filter.Eventually.of_forall` (source line 663) -/

theorem Filter.Eventually.of_forall {p : α → Prop} {f : Filter α} (hp : ∀ x, p x) :
    ∀ᶠ x in f, p x :=
  univ_mem' hp

/-! ## U135 · `Filter.eventually_false_iff_eq_bot` (source line 666) -/

theorem Filter.eventually_false_iff_eq_bot {f : Filter α} :
    (∀ᶠ x in f, False) ↔ f = ⊥ :=
  empty_mem_iff_bot

/-! ## U136 · `Filter.eventually_const` (source line 670) -/

theorem Filter.eventually_const {f : Filter α} [t : f.NeBot] {p : Prop} :
    (∀ᶠ x in f, p) ↔ p := by
  by_cases h : p <;> simp [h, t.ne]

/-! ## U137 · `Filter.const_eventuallyEq'` (source line 674) -/

theorem Filter.const_eventuallyEq' {f : Filter α} [f.NeBot] {a b : β} :
    (∀ᶠ x in f, a = b) ↔ a = b :=
  eventually_const

/-! ## U138 · `Filter.const_eventuallyEq` (source line 677) -/

theorem Filter.const_eventuallyEq {f : Filter α} [f.NeBot] {a b : β} :
    ((fun x => a) =ᶠ[f] fun x => b) ↔ a = b :=
  @const_eventuallyEq' _ _ _ _ a b

/-! ## U139 · `Filter.eventually_iff_exists_mem` (source line 681) -/

theorem Filter.eventually_iff_exists_mem {p : α → Prop} {f : Filter α} :
    (∀ᶠ x in f, p x) ↔ ∃ v ∈ f, ∀ y ∈ v, p y :=
  exists_mem_subset_iff.symm

/-! ## U140 · `Filter.Eventually.exists_mem` (source line 685) -/

theorem Filter.Eventually.exists_mem {p : α → Prop} {f : Filter α} (hp : ∀ᶠ x in f, p x) :
    ∃ v ∈ f, ∀ y ∈ v, p y :=
  eventually_iff_exists_mem.1 hp

/-! ## U141 · `Filter.Eventually.mp` (source line 689) -/

theorem Filter.Eventually.mp {p q : α → Prop} {f : Filter α} (hp : ∀ᶠ x in f, p x)
    (hq : ∀ᶠ x in f, p x → q x) : ∀ᶠ x in f, q x :=
  mp_mem hp hq

/-! ## U142 · `Filter.Eventually.mono` (source line 693) -/

theorem Filter.Eventually.mono {p q : α → Prop} {f : Filter α} (hp : ∀ᶠ x in f, p x)
    (hq : ∀ x, p x → q x) : ∀ᶠ x in f, q x :=
  hp.mp (Eventually.of_forall hq)

/-! ## U143 · `Filter.forall_eventually_of_eventually_forall` (source line 698) -/

theorem Filter.forall_eventually_of_eventually_forall {f : Filter α} {p : α → β → Prop}
    (h : ∀ᶠ x in f, ∀ y, p x y) : ∀ y, ∀ᶠ x in f, p x y :=
  fun y => h.mono fun _ h => h y

/-! ## U144 · `Filter.eventually_and` (source line 702) -/

theorem Filter.eventually_and {p q : α → Prop} {f : Filter α} :
    (∀ᶠ x in f, p x ∧ q x) ↔ (∀ᶠ x in f, p x) ∧ ∀ᶠ x in f, q x :=
  inter_mem_iff

/-! ## U145 · `Filter.Eventually.congr` (source line 707) -/

theorem Filter.Eventually.congr {f : Filter α} {p q : α → Prop} (h' : ∀ᶠ x in f, p x)
    (h : ∀ᶠ x in f, p x ↔ q x) : ∀ᶠ x in f, q x :=
  h'.mp (h.mono fun _ hx => hx.mp)

/-! ## U146 · `Filter.eventually_congr` (source line 711) -/

theorem Filter.eventually_congr {f : Filter α} {p q : α → Prop} (h : ∀ᶠ x in f, p x ↔ q x) :
    (∀ᶠ x in f, p x) ↔ ∀ᶠ x in f, q x :=
  ⟨fun hp => hp.congr h, fun hq => hq.congr <| by simpa only [Iff.comm] using h⟩

/-! ## U147 · `Filter.eventually_or_distrib_left` (source line 715) -/

theorem Filter.eventually_or_distrib_left {f : Filter α} {p : Prop} {q : α → Prop} :
    (∀ᶠ x in f, p ∨ q x) ↔ p ∨ ∀ᶠ x in f, q x := by
  by_cases h : p
  · simp [h]
  · simp [h]

/-! ## U148 · `Filter.eventually_or_distrib_right` (source line 720) -/

theorem Filter.eventually_or_distrib_right {f : Filter α} {p : α → Prop} {q : Prop} :
    (∀ᶠ x in f, p x ∨ q) ↔ (∀ᶠ x in f, p x) ∨ q := by
  simp only [@or_comm _ q, eventually_or_distrib_left]

/-! ## U149 · `Filter.eventually_imp_distrib_left` (source line 725) -/

theorem Filter.eventually_imp_distrib_left {f : Filter α} {p : Prop} {q : α → Prop} :
    (∀ᶠ x in f, p → q x) ↔ p → ∀ᶠ x in f, q x := by
  simp only [imp_iff_not_or, eventually_or_distrib_left]

/-! ## U150 · `Filter.eventually_bot` (source line 729) -/

theorem Filter.eventually_bot {p : α → Prop} : ∀ᶠ x in ⊥, p x :=
  ⟨⟩

/-! ## U151 · `Filter.eventually_top` (source line 733) -/

theorem Filter.eventually_top {p : α → Prop} : (∀ᶠ x in ⊤, p x) ↔ ∀ x, p x :=
  Iff.rfl

/-! ## U152 · `Filter.eventually_sup` (source line 737) -/

theorem Filter.eventually_sup {p : α → Prop} {f g : Filter α} :
    (∀ᶠ x in f ⊔ g, p x) ↔ (∀ᶠ x in f, p x) ∧ ∀ᶠ x in g, p x :=
  Iff.rfl

/-! ## U153 · `Filter.eventually_sSup` (source line 742) -/

theorem Filter.eventually_sSup {p : α → Prop} {fs : Set (Filter α)} :
    (∀ᶠ x in sSup fs, p x) ↔ ∀ f ∈ fs, ∀ᶠ x in f, p x :=
  Iff.rfl

/-! ## U154 · `Filter.eventually_iSup` (source line 747) -/

theorem Filter.eventually_iSup {p : α → Prop} {fs : ι → Filter α} :
    (∀ᶠ x in ⨆ b, fs b, p x) ↔ ∀ b, ∀ᶠ x in fs b, p x :=
  mem_iSup

/-! ## U155 · `Filter.eventually_principal` (source line 752) -/

theorem Filter.eventually_principal {a : Set α} {p : α → Prop} :
    (∀ᶠ x in 𝓟 a, p x) ↔ ∀ x ∈ a, p x :=
  Iff.rfl

/-! ## U156 · `Filter.Eventually.forall_mem` (source line 756, universe `u_2`) -/

theorem Filter.Eventually.forall_mem {α : Type u_2} {f : Filter α} {s : Set α}
    {P : α → Prop} (hP : ∀ᶠ x in f, P x) (hf : 𝓟 s ≤ f) : ∀ x ∈ s, P x :=
  Filter.eventually_principal.mp (hP.filter_mono hf)

/-! ## U157 · `Filter.eventually_inf` (source line 760) -/

theorem Filter.eventually_inf {f g : Filter α} {p : α → Prop} :
    (∀ᶠ x in f ⊓ g, p x) ↔ ∃ s ∈ f, ∃ t ∈ g, ∀ x ∈ s ∩ t, p x :=
  mem_inf_iff_superset

/-! ## U158 · `Filter.eventually_inf_principal` (source line 764) -/

theorem Filter.eventually_inf_principal {f : Filter α} {p : α → Prop} {s : Set α} :
    (∀ᶠ x in f ⊓ 𝓟 s, p x) ↔ ∀ᶠ x in f, x ∈ s → p x :=
  mem_inf_principal

/-! ## U159 · `Filter.eventually_iff_all_subsets` (source line 768) -/

theorem Filter.eventually_iff_all_subsets {f : Filter α} {p : α → Prop} :
    (∀ᶠ x in f, p x) ↔ ∀ (s : Set α), ∀ᶠ x in f, x ∈ s → p x where
  mp h _ := by filter_upwards [h] with _ pa _ using pa
  mpr h := by filter_upwards [h univ] with _ pa using pa (by simp)

/-! ## U160 · `Filter.Eventually.frequently` (source line 775) -/

theorem Filter.Eventually.frequently {f : Filter α} [f.NeBot] {p : α → Prop}
    (h : ∀ᶠ x in f, p x) : ∃ᶠ x in f, p x :=
  compl_notMem h

/-! ## U161 · `Filter.Frequently.of_forall` (source line 779) -/

theorem Filter.Frequently.of_forall {f : Filter α} [f.NeBot] {p : α → Prop} (h : ∀ x, p x) :
    ∃ᶠ x in f, p x :=
  Eventually.frequently (Eventually.of_forall h)

/-! ## U162 · `Filter.Frequently.mp` (source line 783) -/

theorem Filter.Frequently.mp {p q : α → Prop} {f : Filter α} (h : ∃ᶠ x in f, p x)
    (hpq : ∀ᶠ x in f, p x → q x) : ∃ᶠ x in f, q x :=
  mt (fun hq => hq.mp <| hpq.mono fun _ => mt) h

/-! ## U163 · `Filter.frequently_congr` (source line 787) -/

lemma Filter.frequently_congr {p q : α → Prop} {f : Filter α} (h : ∀ᶠ x in f, p x ↔ q x) :
    (∃ᶠ x in f, p x) ↔ ∃ᶠ x in f, q x :=
  ⟨fun h' ↦ h'.mp (h.mono fun _ ↦ Iff.mp), fun h' ↦ h'.mp (h.mono fun _ ↦ Iff.mpr)⟩

/-! ## U164 · `Filter.Frequently.filter_mono` (source line 791) -/

theorem Filter.Frequently.filter_mono {p : α → Prop} {f g : Filter α} (h : ∃ᶠ x in f, p x)
    (hle : f ≤ g) : ∃ᶠ x in g, p x :=
  mt (fun h' => h'.filter_mono hle) h

/-! ## U165 · `Filter.Frequently.mono` (source line 795) -/

theorem Filter.Frequently.mono {p q : α → Prop} {f : Filter α} (h : ∃ᶠ x in f, p x)
    (hpq : ∀ x, p x → q x) : ∃ᶠ x in f, q x :=
  h.mp (Eventually.of_forall hpq)

/-! ## U166 · `Filter.Frequently.and_eventually` (source line 800) -/

theorem Filter.Frequently.and_eventually {p q : α → Prop} {f : Filter α}
    (hp : ∃ᶠ x in f, p x) (hq : ∀ᶠ x in f, q x) : ∃ᶠ x in f, p x ∧ q x := by
  refine mt (fun h => hq.mp <| h.mono ?_) hp
  exact fun x hpq hq hp => hpq ⟨hp, hq⟩

/-! ## U167 · `Filter.Eventually.and_frequently` (source line 805) -/

theorem Filter.Eventually.and_frequently {p q : α → Prop} {f : Filter α}
    (hp : ∀ᶠ x in f, p x) (hq : ∃ᶠ x in f, q x) : ∃ᶠ x in f, p x ∧ q x := by
  simpa only [and_comm] using hq.and_eventually hp

/-! ## U168 · `Filter.Frequently.exists` (source line 809) -/

theorem Filter.Frequently.exists {p : α → Prop} {f : Filter α} (hp : ∃ᶠ x in f, p x) :
    ∃ x, p x := by
  by_contra H
  replace H : ∀ᶠ x in f, ¬p x := Eventually.of_forall (not_exists.1 H)
  exact hp H

/-! ## U169 · `Filter.Eventually.exists` (source line 814) -/

theorem Filter.Eventually.exists {p : α → Prop} {f : Filter α} [f.NeBot]
    (hp : ∀ᶠ x in f, p x) : ∃ x, p x :=
  hp.frequently.exists

/-! ## U170 · `Filter.frequently_iff_neBot` (source line 818) -/

lemma Filter.frequently_iff_neBot {l : Filter α} {p : α → Prop} :
    (∃ᶠ x in l, p x) ↔ (l ⊓ 𝓟 { x | p x }).NeBot := by
  rw [neBot_iff, Ne, inf_principal_eq_bot]; rfl

/-! ## U171 · `Filter.frequently_mem_iff_neBot` (source line 822) -/

lemma Filter.frequently_mem_iff_neBot {l : Filter α} {s : Set α} :
    (∃ᶠ x in l, x ∈ s) ↔ (l ⊓ 𝓟 s).NeBot :=
  frequently_iff_neBot

/-! ## U172 · `Filter.frequently_iff_forall_eventually_exists_and` (source line 825) -/

theorem Filter.frequently_iff_forall_eventually_exists_and {p : α → Prop} {f : Filter α} :
    (∃ᶠ x in f, p x) ↔ ∀ {q : α → Prop}, (∀ᶠ x in f, q x) → ∃ x, p x ∧ q x :=
  ⟨fun hp _ hq => (hp.and_eventually hq).exists, fun H hp => by
    simpa only [and_not_self_iff, exists_false] using H hp⟩

/-! ## U173 · `Filter.frequently_iff` (source line 830) -/

theorem Filter.frequently_iff {f : Filter α} {P : α → Prop} :
    (∃ᶠ x in f, P x) ↔ ∀ {U : Set α}, U ∈ f → ∃ x ∈ U, P x := by
  simp only [frequently_iff_forall_eventually_exists_and, @and_comm (P _),
    Set.ofPred_bijective.surjective.forall, Filter.Eventually, mem_ofPred]

/-! ## U174 · `Filter.not_eventually` (source line 835) -/

theorem Filter.not_eventually {p : α → Prop} {f : Filter α} :
    (¬∀ᶠ x in f, p x) ↔ ∃ᶠ x in f, ¬p x :=
  not_congr <| eventually_congr <| Eventually.of_forall fun _ => not_not.symm

/-! ## U175 · `Filter.not_frequently` (source line 839) -/

theorem Filter.not_frequently {p : α → Prop} {f : Filter α} :
    (¬∃ᶠ x in f, p x) ↔ ∀ᶠ x in f, ¬p x := by
  exact not_not

end BetaFilterBasic
