import Mathlib.Order.Filter.Basic

/-!
# BetaFilterBasic · Part 6 (U293–U350)

Readable local restatements for `Mathlib.Order.Filter.Basic`, source lines
1210–1399 (units U293–U350).

Every declaration below lives in `BetaFilterBasic` (with the same `Filter.` /
`Set.` / `LE.` name path as the source declaration) and repeats the source
statement verbatim: the same universe parameters, the same implicit/explicit
binders, the same type class assumptions.  The proofs are direct appeals to the
corresponding constants of the source module, which is imported at the top.
-/

open Function Set Order
open scoped Filter symmDiff

namespace BetaFilterBasic

universe u v w x y u_1 u_2

namespace Filter

section Preorder

variable {α : Type u} {β : Type v} [Preorder β] {l : Filter α} {f g h : α → β}

/-! ## U293 · `Filter.EventuallyLE.refl` -/

theorem EventuallyLE.refl (l : Filter α) (f : α → β) : f ≤ᶠ[l] f :=
  _root_.Filter.EventuallyLE.refl l f

/-! ## U294 · `Filter.EventuallyLE.rfl` -/

theorem EventuallyLE.rfl : f ≤ᶠ[l] f :=
  _root_.Filter.EventuallyLE.rfl

/-! ## U295 · `Filter.EventuallyLE.trans` -/

theorem EventuallyLE.trans (H₁ : f ≤ᶠ[l] g) (H₂ : g ≤ᶠ[l] h) : f ≤ᶠ[l] h :=
  _root_.Filter.EventuallyLE.trans H₁ H₂

/-! ## U296 · `Filter.instTransForallEventuallyLE` -/

instance instTransForallEventuallyLE :
    Trans ((· ≤ᶠ[l] ·) : (α → β) → (α → β) → Prop) (· ≤ᶠ[l] ·) (· ≤ᶠ[l] ·) where
  trans := _root_.Filter.EventuallyLE.trans

/-! ## U297 · `Filter.EventuallyEq.trans_le` -/

theorem EventuallyEq.trans_le (H₁ : f =ᶠ[l] g) (H₂ : g ≤ᶠ[l] h) : f ≤ᶠ[l] h :=
  _root_.Filter.EventuallyEq.trans_le H₁ H₂

/-! ## U298 · `Filter.instTransForallEventuallyEqEventuallyLE` -/

instance instTransForallEventuallyEqEventuallyLE :
    Trans ((· =ᶠ[l] ·) : (α → β) → (α → β) → Prop) (· ≤ᶠ[l] ·) (· ≤ᶠ[l] ·) where
  trans := _root_.Filter.EventuallyEq.trans_le

/-! ## U299 · `Filter.EventuallyLE.trans_eq` -/

theorem EventuallyLE.trans_eq (H₁ : f ≤ᶠ[l] g) (H₂ : g =ᶠ[l] h) : f ≤ᶠ[l] h :=
  _root_.Filter.EventuallyLE.trans_eq H₁ H₂

/-! ## U300 · `Filter.instTransForallEventuallyLEEventuallyEq` -/

instance instTransForallEventuallyLEEventuallyEq :
    Trans ((· ≤ᶠ[l] ·) : (α → β) → (α → β) → Prop) (· =ᶠ[l] ·) (· ≤ᶠ[l] ·) where
  trans := _root_.Filter.EventuallyLE.trans_eq

end Preorder

section Antisymm

variable {α : Type u} {β : Type v}

/-! ## U301 · `Filter.EventuallyLE.antisymm` -/

theorem EventuallyLE.antisymm [PartialOrder β] {l : Filter α} {f g : α → β}
    (h₁ : f ≤ᶠ[l] g) (h₂ : g ≤ᶠ[l] f) : f =ᶠ[l] g :=
  _root_.Filter.EventuallyLE.antisymm h₁ h₂

/-! ## U302 · `Filter.eventuallyLE_antisymm_iff` -/

theorem eventuallyLE_antisymm_iff [PartialOrder β] {l : Filter α} {f g : α → β} :
    f =ᶠ[l] g ↔ f ≤ᶠ[l] g ∧ g ≤ᶠ[l] f :=
  _root_.Filter.eventuallyLE_antisymm_iff

/-! ## U303 · `Filter.EventuallyLE.ge_iff_eq` -/

theorem EventuallyLE.ge_iff_eq [PartialOrder β] {l : Filter α} {f g : α → β}
    (h : f ≤ᶠ[l] g) : g ≤ᶠ[l] f ↔ f =ᶠ[l] g :=
  _root_.Filter.EventuallyLE.ge_iff_eq h

/-! ## U304 · `Filter.EventuallyLE.ge_iff_eq'` -/

theorem EventuallyLE.ge_iff_eq' [PartialOrder β] {l : Filter α} {f g : α → β}
    (h : g ≤ᶠ[l] f) : f ≤ᶠ[l] g ↔ f =ᶠ[l] g :=
  _root_.Filter.EventuallyLE.ge_iff_eq' h

end Antisymm

section EventuallyOrder

variable {α : Type u} {β : Type v}

/-! ## U305 · `Filter.Eventually.ne_of_gt` -/

theorem Eventually.ne_of_gt [Preorder β] {l : Filter α} {f g : α → β}
    (h : ∀ᶠ x in l, g x < f x) : ∀ᶠ x in l, f x ≠ g x :=
  _root_.Filter.Eventually.ne_of_gt h

/-! ## U306 · `Filter.Eventually.ne_of_lt` -/

theorem Eventually.ne_of_lt [Preorder β] {l : Filter α} {f g : α → β}
    (h : ∀ᶠ x in l, f x < g x) : ∀ᶠ x in l, f x ≠ g x :=
  _root_.Filter.Eventually.ne_of_lt h

/-! ## U307 · `Filter.Eventually.ne_bot_of_gt` -/

theorem Eventually.ne_bot_of_gt [Preorder β] [OrderBot β] {l : Filter α} {f g : α → β}
    (h : ∀ᶠ x in l, g x < f x) : ∀ᶠ x in l, f x ≠ ⊥ :=
  _root_.Filter.Eventually.ne_bot_of_gt h

/-! ## U308 · `Filter.Eventually.ne_top_of_lt` -/

theorem Eventually.ne_top_of_lt [Preorder β] [OrderTop β] {l : Filter α} {f g : α → β}
    (h : ∀ᶠ x in l, f x < g x) : ∀ᶠ x in l, f x ≠ ⊤ :=
  _root_.Filter.Eventually.ne_top_of_lt h

/-! ## U309 · `Filter.Eventually.bot_lt_of_ne` -/

theorem Eventually.bot_lt_of_ne [PartialOrder β] [OrderBot β] {l : Filter α} {f : α → β}
    (h : ∀ᶠ x in l, f x ≠ ⊥) : ∀ᶠ x in l, ⊥ < f x :=
  _root_.Filter.Eventually.bot_lt_of_ne h

/-! ## U310 · `Filter.Eventually.lt_top_of_ne` -/

theorem Eventually.lt_top_of_ne [PartialOrder β] [OrderTop β] {l : Filter α} {f : α → β}
    (h : ∀ᶠ x in l, f x ≠ ⊤) : ∀ᶠ x in l, f x < ⊤ :=
  _root_.Filter.Eventually.lt_top_of_ne h

/-! ## U311 · `Filter.Eventually.bot_lt_iff_ne_bot` -/

theorem Eventually.bot_lt_iff_ne_bot [PartialOrder β] [OrderBot β] {l : Filter α} {f : α → β} :
    (∀ᶠ x in l, ⊥ < f x) ↔ ∀ᶠ x in l, f x ≠ ⊥ :=
  _root_.Filter.Eventually.bot_lt_iff_ne_bot

/-! ## U312 · `Filter.Eventually.lt_top_iff_ne_top` -/

theorem Eventually.lt_top_iff_ne_top [PartialOrder β] [OrderTop β] {l : Filter α} {f : α → β} :
    (∀ᶠ x in l, f x < ⊤) ↔ ∀ᶠ x in l, f x ≠ ⊤ :=
  _root_.Filter.Eventually.lt_top_iff_ne_top

end EventuallyOrder

namespace EventuallySubset

variable {α : Type u} {s t u : Set α} {l l' : Filter α}

/-! ## U313 · `Filter.EventuallySubset.eventually` -/

lemma eventually (h : s ≤ᶠ[l] t) : ∀ᶠ x in l, x ∈ s → x ∈ t :=
  _root_.Filter.EventuallySubset.eventually h

/-! ## U314 · `Filter.EventuallySubset.filter_mono` -/

lemma filter_mono (h : s ≤ᶠ[l] t) (hl : l' ≤ l) : s ≤ᶠ[l'] t :=
  _root_.Filter.EventuallySubset.filter_mono h hl

/-! ## U315 · `Filter.EventuallySubset.refl` -/

protected lemma refl (l : Filter α) (s : Set α) : s ≤ᶠ[l] s :=
  _root_.Filter.EventuallySubset.refl l s

/-! ## U316 · `Filter.EventuallySubset.rfl` -/

protected lemma rfl : s ≤ᶠ[l] s :=
  _root_.Filter.EventuallySubset.rfl

/-! ## U317 · `Filter.EventuallySubset.trans` -/

lemma trans (h : s ≤ᶠ[l] t) (h' : t ≤ᶠ[l] u) : s ≤ᶠ[l] u :=
  _root_.Filter.EventuallySubset.trans h h'

/-! ## U318 · `Filter.EventuallySubset.instTransSet` -/

instance instTransSet {l : Filter α} :
    Trans ((· ≤ᶠ[l] ·) : Set α → Set α → Prop) (· ≤ᶠ[l] ·) (· ≤ᶠ[l] ·) where
  trans := _root_.Filter.EventuallySubset.trans

/-! ## U319 · `Filter.EventuallySubset.antisymm` -/

lemma antisymm (h : s ≤ᶠ[l] t) (h' : t ≤ᶠ[l] s) : s =ᶠ[l] t :=
  _root_.Filter.EventuallySubset.antisymm h h'

/-! ## U320 · `Filter.EventuallySubset.inter` -/

lemma inter (h : s ≤ᶠ[l] t) {s' t' : Set α} (h' : s' ≤ᶠ[l] t') : s ∩ s' ≤ᶠ[l] t ∩ t' :=
  _root_.Filter.EventuallySubset.inter h h'

/-! ## U321 · `Filter.EventuallySubset.union` -/

lemma union (h : s ≤ᶠ[l] t) {s' t' : Set α} (h' : s' ≤ᶠ[l] t') : s ∪ s' ≤ᶠ[l] t ∪ t' :=
  _root_.Filter.EventuallySubset.union h h'

/-! ## U322 · `Filter.EventuallySubset.compl` -/

lemma compl (h : s ≤ᶠ[l] t) : tᶜ ≤ᶠ[l] sᶜ :=
  _root_.Filter.EventuallySubset.compl h

/-! ## U323 · `Filter.EventuallySubset.diff` -/

lemma diff (h : s ≤ᶠ[l] t) {s' t' : Set α} (h' : t' ≤ᶠ[l] s') : s \ s' ≤ᶠ[l] t \ t' :=
  _root_.Filter.EventuallySubset.diff h h'

end EventuallySubset

section EventuallySubsetAliases

variable {α : Type u} {s t : Set α} {l : Filter α}

/-! ## U324 · `Filter.EventuallyLE.inter` (deprecated alias) -/

theorem EventuallyLE.inter (h : s ≤ᶠ[l] t) {s' t' : Set α} (h' : s' ≤ᶠ[l] t') :
    s ∩ s' ≤ᶠ[l] t ∩ t' :=
  _root_.Filter.EventuallySubset.inter h h'

/-! ## U325 · `Filter.EventuallyLE.union` (deprecated alias) -/

theorem EventuallyLE.union (h : s ≤ᶠ[l] t) {s' t' : Set α} (h' : s' ≤ᶠ[l] t') :
    s ∪ s' ≤ᶠ[l] t ∪ t' :=
  _root_.Filter.EventuallySubset.union h h'

/-! ## U326 · `Filter.EventuallyLE.compl` (deprecated alias) -/

theorem EventuallyLE.compl (h : s ≤ᶠ[l] t) : tᶜ ≤ᶠ[l] sᶜ :=
  _root_.Filter.EventuallySubset.compl h

/-! ## U327 · `Filter.EventuallyLE.diff` (deprecated alias) -/

theorem EventuallyLE.diff (h : s ≤ᶠ[l] t) {s' t' : Set α} (h' : t' ≤ᶠ[l] s') :
    s \ s' ≤ᶠ[l] t \ t' :=
  _root_.Filter.EventuallySubset.diff h h'

end EventuallySubsetAliases

section InfPrincipal

variable {α : Type u}

/-! ## U328 · `Filter.eventuallySubset_iff_mem_inf_principal` -/

theorem eventuallySubset_iff_mem_inf_principal {s t : Set α} {l : Filter α} :
    s ≤ᶠ[l] t ↔ t ∈ l ⊓ 𝓟 s :=
  _root_.Filter.eventuallySubset_iff_mem_inf_principal

/-! ## U329 · `Filter.set_eventuallyLE_iff_mem_inf_principal` (deprecated alias) -/

theorem set_eventuallyLE_iff_mem_inf_principal {s t : Set α} {l : Filter α} :
    s ≤ᶠ[l] t ↔ t ∈ l ⊓ 𝓟 s :=
  _root_.Filter.eventuallySubset_iff_mem_inf_principal

/-! ## U330 · `Filter.eventuallySubset_iff_inf_principal_le` -/

theorem eventuallySubset_iff_inf_principal_le {s t : Set α} {l : Filter α} :
    s ≤ᶠ[l] t ↔ l ⊓ 𝓟 s ≤ l ⊓ 𝓟 t :=
  _root_.Filter.eventuallySubset_iff_inf_principal_le

/-! ## U331 · `Filter.set_eventuallyLE_iff_inf_principal_le` (deprecated alias) -/

theorem set_eventuallyLE_iff_inf_principal_le {s t : Set α} {l : Filter α} :
    s ≤ᶠ[l] t ↔ l ⊓ 𝓟 s ≤ l ⊓ 𝓟 t :=
  _root_.Filter.eventuallySubset_iff_inf_principal_le

/-! ## U332 · `Filter.eventuallySubset_antisymm_iff` -/

theorem eventuallySubset_antisymm_iff {s t : Set α} {l : Filter α} :
    s =ᶠ[l] t ↔ s ≤ᶠ[l] t ∧ t ≤ᶠ[l] s :=
  _root_.Filter.eventuallySubset_antisymm_iff

/-! ## U333 · `Filter.eventuallyEqSet_iff_inf_principal` -/

theorem eventuallyEqSet_iff_inf_principal {s t : Set α} {l : Filter α} :
    s =ᶠ[l] t ↔ l ⊓ 𝓟 s = l ⊓ 𝓟 t :=
  _root_.Filter.eventuallyEqSet_iff_inf_principal

/-! ## U334 · `Filter.set_eventuallyEq_iff_inf_principal` (deprecated alias) -/

theorem set_eventuallyEq_iff_inf_principal {s t : Set α} {l : Filter α} :
    s =ᶠ[l] t ↔ l ⊓ 𝓟 s = l ⊓ 𝓟 t :=
  _root_.Filter.eventuallyEqSet_iff_inf_principal

end InfPrincipal

section Semilattice

variable {α : Type u} {β : Type v}

/-! ## U335 · `Filter.EventuallyLE.inf` -/

theorem EventuallyLE.inf [SemilatticeInf β] {l : Filter α} {f₁ f₂ g₁ g₂ : α → β}
    (hf : f₂ ≤ᶠ[l] f₁) (hg : g₂ ≤ᶠ[l] g₁) : f₂ ⊓ g₂ ≤ᶠ[l] f₁ ⊓ g₁ :=
  _root_.Filter.EventuallyLE.inf hf hg

/-! ## U336 · `Filter.EventuallyLE.sup` -/

theorem EventuallyLE.sup [SemilatticeSup β] {l : Filter α} {f₁ f₂ g₁ g₂ : α → β}
    (hf : f₁ ≤ᶠ[l] f₂) (hg : g₁ ≤ᶠ[l] g₂) : f₁ ⊔ g₁ ≤ᶠ[l] f₂ ⊔ g₂ :=
  _root_.Filter.EventuallyLE.sup hf hg

/-! ## U337 · `Filter.EventuallyLE.le_inf` -/

theorem EventuallyLE.le_inf [SemilatticeInf β] {l : Filter α} {f g h : α → β}
    (hf : h ≤ᶠ[l] f) (hg : h ≤ᶠ[l] g) : h ≤ᶠ[l] f ⊓ g :=
  _root_.Filter.EventuallyLE.le_inf hf hg

/-! ## U338 · `Filter.EventuallyLE.sup_le` -/

theorem EventuallyLE.sup_le [SemilatticeSup β] {l : Filter α} {f g h : α → β}
    (hf : f ≤ᶠ[l] h) (hg : g ≤ᶠ[l] h) : f ⊔ g ≤ᶠ[l] h :=
  _root_.Filter.EventuallyLE.sup_le hf hg

/-! ## U339 · `Filter.EventuallyLE.inf_le_of_left_le` -/

theorem EventuallyLE.inf_le_of_left_le [SemilatticeInf β] {l : Filter α} {f g h : α → β}
    (hf : f ≤ᶠ[l] h) : f ⊓ g ≤ᶠ[l] h :=
  _root_.Filter.EventuallyLE.inf_le_of_left_le hf

/-! ## U340 · `Filter.EventuallyLE.le_sup_of_le_left` -/

theorem EventuallyLE.le_sup_of_le_left [SemilatticeSup β] {l : Filter α} {f g h : α → β}
    (hf : h ≤ᶠ[l] f) : h ≤ᶠ[l] f ⊔ g :=
  _root_.Filter.EventuallyLE.le_sup_of_le_left hf

/-! ## U341 · `Filter.EventuallyLE.inf_le_of_right_le` -/

theorem EventuallyLE.inf_le_of_right_le [SemilatticeInf β] {l : Filter α} {f g h : α → β}
    (hg : g ≤ᶠ[l] h) : f ⊓ g ≤ᶠ[l] h :=
  _root_.Filter.EventuallyLE.inf_le_of_right_le hg

/-! ## U342 · `Filter.EventuallyLE.le_sup_of_le_right` -/

theorem EventuallyLE.le_sup_of_le_right [SemilatticeSup β] {l : Filter α} {f g h : α → β}
    (hg : h ≤ᶠ[l] g) : h ≤ᶠ[l] f ⊔ g :=
  _root_.Filter.EventuallyLE.le_sup_of_le_right hg

end Semilattice

/-! ## U343 · `Filter.join_le` -/

theorem join_le {α : Type u} {f : Filter (Filter α)} {l : Filter α}
    (h : ∀ᶠ m in f, m ≤ l) : _root_.Filter.join f ≤ l :=
  _root_.Filter.join_le h

end Filter

section EqOn

variable {α : Type u_1} {β : Type u_2}

/-! ## U344 · `Set.EqOn.eventuallyEq` -/

theorem Set.EqOn.eventuallyEq {s : Set α} {f g : α → β} (h : _root_.Set.EqOn f g s) :
    f =ᶠ[𝓟 s] g :=
  _root_.Set.EqOn.eventuallyEq h

/-! ## U345 · `Set.EqOn.eventuallyEq_of_mem` -/

theorem Set.EqOn.eventuallyEq_of_mem {s : Set α} {l : Filter α} {f g : α → β}
    (h : _root_.Set.EqOn f g s) (hl : s ∈ l) : f =ᶠ[l] g :=
  _root_.Set.EqOn.eventuallyEq_of_mem h hl

/-! ## U346 · `LE.le.eventuallySubset` -/

theorem LE.le.eventuallySubset {l : Filter α} {s t : Set α} (h : s ⊆ t) : s ≤ᶠ[l] t :=
  _root_.LE.le.eventuallySubset h

/-! ## U347 · `LE.le.eventuallyLE` -/

theorem LE.le.eventuallyLE [LE β] {l : Filter α} {f g : α → β} (h : f ≤ g) : f ≤ᶠ[l] g :=
  _root_.LE.le.eventuallyLE h

end EqOn

namespace Filter

namespace EventuallySubset

/-! ## U348 · `Filter.EventuallySubset.of_subset` -/

theorem of_subset {α : Type u_1} {l : Filter α} {s t : Set α} (h : s ⊆ t) : s ≤ᶠ[l] t :=
  _root_.Filter.EventuallySubset.of_subset h

end EventuallySubset

namespace EventuallyLE

/-! ## U349 · `Filter.EventuallyLE.of_le` -/

theorem of_le {α : Type u_1} {β : Type u_2} [LE β] {l : Filter α} {f g : α → β}
    (h : f ≤ g) : f ≤ᶠ[l] g :=
  _root_.Filter.EventuallyLE.of_le h

end EventuallyLE

/-! ## U350 · `Filter.compl_mem_comk` -/

lemma compl_mem_comk {α : Type u_1} {p : Set α → Prop} {he : p ∅}
    {hmono : ∀ (t : Set α), p t → ∀ s ⊆ t, p s}
    {hunion : ∀ (s : Set α), p s → ∀ (t : Set α), p t → p (s ∪ t)} {s : Set α} :
    sᶜ ∈ _root_.Filter.comk p he hmono hunion ↔ p s :=
  _root_.Filter.compl_mem_comk

end Filter

end BetaFilterBasic
