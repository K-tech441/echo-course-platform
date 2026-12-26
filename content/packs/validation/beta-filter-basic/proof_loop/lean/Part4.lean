import Mathlib.Order.Filter.Basic

/-!
# BetaFilterBasic · Part 4（U176–U233）

`Frequently`（频繁成立）的分配律、Skolem 化，以及「最终相等」关系
`EventuallyEq`（`=ᶠ`）的基本 API。

Source module: `Mathlib.Order.Filter.Basic`, lines 843–1047.
每条声明都是源声明的本地重述（类型相同），证明跟随源证明（可读化）。

Note on names: local names are `BetaFilterBasic.Filter.*` (resp.
`BetaFilterBasic.Eq.eventuallyEq` for the `_root_.Eq.eventuallyEq` alias), so the
nested `namespace Filter` statement below is a declaration-name prefix, not an
`open Filter`; the root namespace `Filter` has been opened at top level.
-/

open Function Set Order Filter
open scoped symmDiff

namespace BetaFilterBasic

universe u v w x y u_2 u_3

variable {α : Type u} {β : Type v} {γ : Type w} {δ : Type u_2}

variable {l : Filter α} {f g : α → β}

/-! ## U176 · `Filter.frequently_true_iff_neBot` (源 L843) -/

theorem Filter.frequently_true_iff_neBot (f : Filter α) :
    (∃ᶠ _ in f, True) ↔ NeBot f := by
  simp [frequently_iff_neBot]

/-! ## U177 · `Filter.frequently_false` (源 L847) -/

theorem Filter.frequently_false (f : Filter α) : ¬∃ᶠ _ in f, False := by
  simp

/-! ## U178 · `Filter.frequently_const` (源 L850) -/

theorem Filter.frequently_const {f : Filter α} [NeBot f] {p : Prop} :
    (∃ᶠ _ in f, p) ↔ p := by
  by_cases p <;> simp [*]

/-! ## U179 · `Filter.frequently_or_distrib` (源 L854) -/

theorem Filter.frequently_or_distrib {f : Filter α} {p q : α → Prop} :
    (∃ᶠ x in f, p x ∨ q x) ↔ (∃ᶠ x in f, p x) ∨ ∃ᶠ x in f, q x := by
  simp only [Filter.Frequently, ← not_and_or, not_or, eventually_and]

/-! ## U180 · `Filter.frequently_or_distrib_left` (源 L859) -/

theorem Filter.frequently_or_distrib_left {f : Filter α} [NeBot f] {p : Prop}
    {q : α → Prop} : (∃ᶠ x in f, p ∨ q x) ↔ p ∨ ∃ᶠ x in f, q x := by
  simp

/-! ## U181 · `Filter.frequently_or_distrib_right` (源 L862) -/

theorem Filter.frequently_or_distrib_right {f : Filter α} [NeBot f] {p : α → Prop}
    {q : Prop} : (∃ᶠ x in f, p x ∨ q) ↔ (∃ᶠ x in f, p x) ∨ q := by
  simp

/-! ## U182 · `Filter.frequently_imp_distrib` (源 L865) -/

theorem Filter.frequently_imp_distrib {f : Filter α} {p q : α → Prop} :
    (∃ᶠ x in f, p x → q x) ↔ (∀ᶠ x in f, p x) → ∃ᶠ x in f, q x := by
  simp [imp_iff_not_or]

/-! ## U183 · `Filter.frequently_imp_distrib_left` (源 L869) -/

theorem Filter.frequently_imp_distrib_left {f : Filter α} [NeBot f] {p : Prop}
    {q : α → Prop} : (∃ᶠ x in f, p → q x) ↔ p → ∃ᶠ x in f, q x := by
  simp [frequently_imp_distrib]

/-! ## U184 · `Filter.frequently_imp_distrib_right` (源 L872) -/

theorem Filter.frequently_imp_distrib_right {f : Filter α} [NeBot f] {p : α → Prop}
    {q : Prop} : (∃ᶠ x in f, p x → q) ↔ (∀ᶠ x in f, p x) → q := by
  simp only [frequently_imp_distrib, frequently_const]

/-! ## U185 · `Filter.eventually_imp_distrib_right` (源 L876) -/

theorem Filter.eventually_imp_distrib_right {f : Filter α} {p : α → Prop} {q : Prop} :
    (∀ᶠ x in f, p x → q) ↔ (∃ᶠ x in f, p x) → q := by
  simp only [imp_iff_not_or, eventually_or_distrib_right, not_frequently]

/-! ## U186 · `Filter.frequently_and_distrib_left` (源 L880) -/

theorem Filter.frequently_and_distrib_left {f : Filter α} {p : Prop} {q : α → Prop} :
    (∃ᶠ x in f, p ∧ q x) ↔ p ∧ ∃ᶠ x in f, q x := by
  simp only [Filter.Frequently, not_and, eventually_imp_distrib_left, Classical.not_imp]

/-! ## U187 · `Filter.frequently_and_distrib_right` (源 L885) -/

theorem Filter.frequently_and_distrib_right {f : Filter α} {p : α → Prop} {q : Prop} :
    (∃ᶠ x in f, p x ∧ q) ↔ (∃ᶠ x in f, p x) ∧ q := by
  simp only [@and_comm _ q, frequently_and_distrib_left]

/-! ## U188 · `Filter.frequently_bot` (源 L890) -/

theorem Filter.frequently_bot {p : α → Prop} : ¬∃ᶠ x in ⊥, p x := by
  simp

/-! ## U189 · `Filter.frequently_top` (源 L893) -/

theorem Filter.frequently_top {p : α → Prop} : (∃ᶠ x in ⊤, p x) ↔ ∃ x, p x := by
  simp [Filter.Frequently]

/-! ## U190 · `Filter.frequently_principal` (源 L896) -/

theorem Filter.frequently_principal {a : Set α} {p : α → Prop} :
    (∃ᶠ x in 𝓟 a, p x) ↔ ∃ x ∈ a, p x := by
  simp [Filter.Frequently, not_forall]

/-! ## U191 · `Filter.frequently_inf_principal` (源 L900) -/

theorem Filter.frequently_inf_principal {f : Filter α} {s : Set α} {p : α → Prop} :
    (∃ᶠ x in f ⊓ 𝓟 s, p x) ↔ ∃ᶠ x in f, x ∈ s ∧ p x := by
  simp only [Filter.Frequently, eventually_inf_principal, not_and]

/-! ## U192 · `Filter.Frequently.inf_principal` (源 L904, alias) -/

theorem Filter.Frequently.inf_principal {f : Filter α} {s : Set α} {p : α → Prop} :
    (∃ᶠ x in f, x ∈ s ∧ p x) → ∃ᶠ x in f ⊓ Filter.principal s, p x :=
  Filter.frequently_inf_principal.mpr

/-! ## U193 · `Filter.Frequently.of_inf_principal` (源 L904, alias) -/

theorem Filter.Frequently.of_inf_principal {f : Filter α} {s : Set α} {p : α → Prop} :
    (∃ᶠ x in f ⊓ Filter.principal s, p x) → ∃ᶠ x in f, x ∈ s ∧ p x :=
  Filter.frequently_inf_principal.mp

/-! ## U194 · `Filter.frequently_sup` (源 L906) -/

theorem Filter.frequently_sup {p : α → Prop} {f g : Filter α} :
    (∃ᶠ x in f ⊔ g, p x) ↔ (∃ᶠ x in f, p x) ∨ ∃ᶠ x in g, p x := by
  simp only [Filter.Frequently, eventually_sup, not_and_or]

/-! ## U195 · `Filter.frequently_sSup` (源 L910) -/

theorem Filter.frequently_sSup {p : α → Prop} {fs : Set (Filter α)} :
    (∃ᶠ x in sSup fs, p x) ↔ ∃ f ∈ fs, ∃ᶠ x in f, p x := by
  simp only [Filter.Frequently, not_forall, eventually_sSup, exists_prop]

/-! ## U196 · `Filter.frequently_iSup` (源 L915) -/

theorem Filter.frequently_iSup {p : α → Prop} {fs : β → Filter α} :
    (∃ᶠ x in ⨆ b, fs b, p x) ↔ ∃ b, ∃ᶠ x in fs b, p x := by
  simp only [Filter.Frequently, eventually_iSup, not_forall]

/-! ## U197 · `Filter.Eventually.choice` (源 L920) -/

theorem Filter.Eventually.choice {r : α → β → Prop} {l : Filter α} [l.NeBot]
    (h : ∀ᶠ x in l, ∃ y, r x y) : ∃ f : α → β, ∀ᶠ x in l, r x (f x) := by
  have : Nonempty β := let ⟨_, hx⟩ := h.exists; hx.nonempty
  choose! f hf using fun x (hx : ∃ y, r x y) => hx
  exact ⟨f, h.mono hf⟩

/-! ## U198 · `Filter.skolem` (源 L926) -/

lemma Filter.skolem {ι : Type u_2} {α : ι → Type u_3} [∀ i, Nonempty (α i)]
    {P : ∀ i : ι, α i → Prop} {F : Filter ι} :
    (∀ᶠ i in F, ∃ b, P i b) ↔ ∃ b : (Π i, α i), ∀ᶠ i in F, P i (b i) := by
  classical
  refine ⟨fun H ↦ ?_, fun ⟨b, hb⟩ ↦ hb.mp (.of_forall fun x a ↦ ⟨_, a⟩)⟩
  refine ⟨fun i ↦ if h : ∃ b, P i b then h.choose else Nonempty.some inferInstance, ?_⟩
  filter_upwards [H] with i hi
  exact dite_eq_left hi ▸ hi.choose_spec

/-! ## U199 · `Filter.EventuallyEq.eventually` (源 L942) -/

theorem Filter.EventuallyEq.eventually {l : Filter α} {f g : α → β} (h : f =ᶠ[l] g) :
    ∀ᶠ x in l, f x = g x :=
  h

/-! ## U200 · `Filter.eventuallyEq_top` (源 L944) -/

theorem Filter.eventuallyEq_top {f g : α → β} : f =ᶠ[⊤] g ↔ f = g := by
  simp [Filter.EventuallyEq, funext_iff]

/-! ## U201 · `Filter.EventuallyEq.rw` (源 L946) -/

theorem Filter.EventuallyEq.rw {l : Filter α} {f g : α → β} (h : f =ᶠ[l] g)
    (p : α → β → Prop) (hf : ∀ᶠ x in l, p x (f x)) : ∀ᶠ x in l, p x (g x) :=
  hf.congr <| h.mono fun _ hx => hx ▸ Iff.rfl

/-! ## U202 · `Filter.eventuallyEqSet_iff` (源 L950) -/

theorem Filter.eventuallyEqSet_iff {s t : Set α} {l : Filter α} :
    s =ᶠ[l] t ↔ ∀ᶠ x in l, x ∈ s ↔ x ∈ t :=
  eventually_congr <| Eventually.of_forall fun _ ↦ eq_iff_iff

/-! ## U203 · `Filter.eventuallyEq_set` (源 L953, deprecated alias) -/

theorem Filter.eventuallyEq_set {s t : Set α} {l : Filter α} :
    s =ᶠ[l] t ↔ ∀ᶠ x in l, x ∈ s ↔ x ∈ t :=
  Filter.eventuallyEqSet_iff

/-! ## U204 · `Filter.Eventually.set_eq` (源 L955, alias) -/

theorem Filter.Eventually.set_eq {s t : Set α} {l : Filter α}
    (h : ∀ᶠ x in l, x ∈ s ↔ x ∈ t) : s =ᶠ[l] t :=
  Filter.eventuallyEqSet_iff.mpr h

/-! ## U205 · `Filter.EventuallyEqSet.mem_iff` (源 L955, alias) -/

theorem Filter.EventuallyEqSet.mem_iff {s t : Set α} {l : Filter α} (h : s =ᶠ[l] t) :
    ∀ᶠ x in l, x ∈ s ↔ x ∈ t :=
  Filter.eventuallyEqSet_iff.mp h

/-! ## U206 · `Filter.eventuallyEqSet_empty` (源 L957) -/

theorem Filter.eventuallyEqSet_empty {s : Set α} {l : Filter α} :
    s =ᶠ[l] ∅ ↔ ∀ᶠ x in l, x ∉ s := by
  simp [EventuallyEqSet, EventuallyEq]

/-! ## U207 · `Filter.eventuallyEq_empty` (源 L961, deprecated alias) -/

theorem Filter.eventuallyEq_empty {s : Set α} {l : Filter α} :
    s =ᶠ[l] ∅ ↔ ∀ᶠ x in l, x ∉ s :=
  Filter.eventuallyEqSet_empty

/-! ## U208 · `Filter.eventuallyEqSet_univ` (源 L963) -/

theorem Filter.eventuallyEqSet_univ {s : Set α} {l : Filter α} : s =ᶠ[l] univ ↔ s ∈ l := by
  simp [eventuallyEqSet_iff]

/-! ## U209 · `Filter.eventuallyEq_univ` (源 L967, deprecated alias) -/

theorem Filter.eventuallyEq_univ {s : Set α} {l : Filter α} : s =ᶠ[l] Set.univ ↔ s ∈ l :=
  Filter.eventuallyEqSet_univ

/-! ## U210 · `Filter.EventuallyEq.exists_mem` (源 L969) -/

theorem Filter.EventuallyEq.exists_mem {l : Filter α} {f g : α → β} (h : f =ᶠ[l] g) :
    ∃ s ∈ l, EqOn f g s :=
  Eventually.exists_mem h

/-! ## U211 · `Filter.eventuallyEq_of_mem` (源 L973) -/

theorem Filter.eventuallyEq_of_mem {l : Filter α} {f g : α → β} {s : Set α}
    (hs : s ∈ l) (h : EqOn f g s) : f =ᶠ[l] g :=
  eventually_of_mem hs h

/-! ## U212 · `Filter.eventuallyEq_iff_exists_mem` (源 L977) -/

theorem Filter.eventuallyEq_iff_exists_mem {l : Filter α} {f g : α → β} :
    f =ᶠ[l] g ↔ ∃ s ∈ l, EqOn f g s :=
  eventually_iff_exists_mem

/-! ## U213 · `Filter.EventuallyEq.filter_mono` (源 L981) -/

theorem Filter.EventuallyEq.filter_mono {l l' : Filter α} {f g : α → β}
    (h₁ : f =ᶠ[l] g) (h₂ : l' ≤ l) : f =ᶠ[l'] g :=
  h₂ h₁

/-! ## U214 · `Filter.EventuallyEq.refl` (源 L985) -/

theorem Filter.EventuallyEq.refl (l : Filter α) (f : α → β) : f =ᶠ[l] f :=
  Eventually.of_forall fun _ => rfl

/-! ## U215 · `Filter.EventuallyEq.rfl` (源 L989) -/

theorem Filter.EventuallyEq.rfl {l : Filter α} {f : α → β} : f =ᶠ[l] f :=
  Filter.EventuallyEq.refl l f

/-! ## U216 · `Filter.EventuallyEq.of_eq` (源 L992) -/

theorem Filter.EventuallyEq.of_eq {l : Filter α} {f g : α → β} (h : f = g) : f =ᶠ[l] g :=
  h ▸ Filter.EventuallyEq.rfl

/-! ## U217 · `Eq.eventuallyEq` (源 L993, alias `_root_.Eq.eventuallyEq`) -/

theorem Eq.eventuallyEq {l : Filter α} {f g : α → β} (h : f = g) : f =ᶠ[l] g :=
  Filter.EventuallyEq.of_eq h

/-! ## U218 · `Filter.EventuallyEq.symm` (源 L995) -/

theorem Filter.EventuallyEq.symm {f g : α → β} {l : Filter α} (H : f =ᶠ[l] g) :
    g =ᶠ[l] f :=
  H.mono fun _ => Eq.symm

/-! ## U219 · `Filter.eventuallyEq_comm` (源 L999) -/

lemma Filter.eventuallyEq_comm {f g : α → β} {l : Filter α} :
    f =ᶠ[l] g ↔ g =ᶠ[l] f :=
  ⟨Filter.EventuallyEq.symm, Filter.EventuallyEq.symm⟩

/-! ## U220 · `Filter.EventuallyEq.trans` (源 L1001) -/

theorem Filter.EventuallyEq.trans {l : Filter α} {f g h : α → β}
    (H₁ : f =ᶠ[l] g) (H₂ : g =ᶠ[l] h) : f =ᶠ[l] h :=
  Filter.EventuallyEq.rw H₂ (fun x y => f x = y) H₁

/-! ## U221 · `Filter.EventuallyEq.congr_left` (源 L1006) -/

theorem Filter.EventuallyEq.congr_left {l : Filter α} {f g h : α → β}
    (H : f =ᶠ[l] g) : f =ᶠ[l] h ↔ g =ᶠ[l] h :=
  ⟨H.symm.trans, H.trans⟩

/-! ## U222 · `Filter.EventuallyEq.congr_right` (源 L1010) -/

theorem Filter.EventuallyEq.congr_right {l : Filter α} {f g h : α → β}
    (H : g =ᶠ[l] h) : f =ᶠ[l] g ↔ f =ᶠ[l] h :=
  ⟨(·.trans H), (·.trans H.symm)⟩

/-! ## U223 · `Filter.instTransForallEventuallyEq` (源 L1014, 匿名实例) -/

instance Filter.instTransForallEventuallyEq {l : Filter α} :
    Trans ((· =ᶠ[l] ·) : (α → β) → (α → β) → Prop) (· =ᶠ[l] ·) (· =ᶠ[l] ·) where
  trans := Filter.EventuallyEq.trans

/-! ## U224 · `Filter.EventuallyEq.prodMk` (源 L1018) -/

theorem Filter.EventuallyEq.prodMk {l : Filter α} {f f' : α → β} (hf : f =ᶠ[l] f')
    {g g' : α → γ} (hg : g =ᶠ[l] g') :
    (fun x => (f x, g x)) =ᶠ[l] fun x => (f' x, g' x) :=
  hf.mp <|
    hg.mono <| by
      intros
      simp only [*]

/-! ## U225 · `Filter.EventuallyEq.fun_comp` (源 L1028) -/

theorem Filter.EventuallyEq.fun_comp {f g : α → β} {l : Filter α} (H : f =ᶠ[l] g)
    (h : β → γ) : h ∘ f =ᶠ[l] h ∘ g :=
  H.mono fun _ hx => congr_arg h hx

/-! ## U226 · `Filter.EventuallyEq.comp₂` (源 L1032) -/

theorem Filter.EventuallyEq.comp₂ {δ : Type u_2} {f f' : α → β} {g g' : α → γ}
    {l : Filter α} (Hf : f =ᶠ[l] f') (h : β → γ → δ) (Hg : g =ᶠ[l] g') :
    (fun x => h (f x) (g x)) =ᶠ[l] fun x => h (f' x) (g' x) :=
  (Hf.prodMk Hg).fun_comp (uncurry h)

/-! ## U227 · `Filter.EventuallyEq.add` (源 L1036, to_additive) -/

theorem Filter.EventuallyEq.add [Add β] {f f' g g' : α → β} {l : Filter α}
    (h : f =ᶠ[l] g) (h' : f' =ᶠ[l] g') : f + f' =ᶠ[l] g + g' :=
  Filter.EventuallyEq.comp₂ h (· + ·) h'

/-! ## U228 · `Filter.EventuallyEq.fun_add` (源 L1036, to_additive to_fun) -/

theorem Filter.EventuallyEq.fun_add [Add β] {f f' g g' : α → β} {l : Filter α}
    (h : f =ᶠ[l] g) (h' : f' =ᶠ[l] g') :
    (fun i => f i + f' i) =ᶠ[l] fun i => g i + g' i :=
  Filter.EventuallyEq.comp₂ h (· + ·) h'

/-! ## U229 · `Filter.EventuallyEq.fun_mul` (源 L1036, to_additive to_fun) -/

theorem Filter.EventuallyEq.fun_mul [Mul β] {f f' g g' : α → β} {l : Filter α}
    (h : f =ᶠ[l] g) (h' : f' =ᶠ[l] g') :
    (fun i => f i * f' i) =ᶠ[l] fun i => g i * g' i :=
  Filter.EventuallyEq.comp₂ h (· * ·) h'

/-! ## U230 · `Filter.EventuallyEq.mul` (源 L1036) -/

theorem Filter.EventuallyEq.mul [Mul β] {f f' g g' : α → β} {l : Filter α}
    (h : f =ᶠ[l] g) (h' : f' =ᶠ[l] g') : f * f' =ᶠ[l] g * g' :=
  Filter.EventuallyEq.comp₂ h (· * ·) h'

/-! ## U231 · `Filter.EventuallyEq.add_left` (源 L1041, to_additive) -/

lemma Filter.EventuallyEq.add_left [Add β] {f₁ f₂ f₃ : α → β} (h : f₁ =ᶠ[l] f₂) :
    f₃ + f₁ =ᶠ[l] f₃ + f₂ :=
  Filter.EventuallyEq.add (by rfl) h

/-! ## U232 · `Filter.EventuallyEq.mul_left` (源 L1041) -/

lemma Filter.EventuallyEq.mul_left [Mul β] {f₁ f₂ f₃ : α → β} (h : f₁ =ᶠ[l] f₂) :
    f₃ * f₁ =ᶠ[l] f₃ * f₂ :=
  Filter.EventuallyEq.mul (by rfl) h

/-! ## U233 · `Filter.EventuallyEq.add_right` (源 L1045, to_additive) -/

lemma Filter.EventuallyEq.add_right [Add β] {f₁ f₂ f₃ : α → β} (h : f₁ =ᶠ[l] f₂) :
    f₁ + f₃ =ᶠ[l] f₂ + f₃ :=
  Filter.EventuallyEq.add h (by rfl)

end BetaFilterBasic
