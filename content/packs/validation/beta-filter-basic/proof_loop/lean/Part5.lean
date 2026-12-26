import Mathlib.Order.Filter.Basic

/-!
# BetaFilterBasic · Part5 (U234–U292)

Local restatements of the source declarations in
`Mathlib.Order.Filter.Basic` (lines 1045–1206): the `EventuallyEq` API for
pointwise operations on functions (`mul_right`, `const_smul`, `inv`, `div`,
`smul`, `star`, `sup`, `inf`, `preimage`, …), the set-level `EventuallyEqSet`
API, and the `EventuallyLE` congruence lemmas.

Each local declaration has the same formal statement (same binders, same
universe parameters, same type) as the corresponding source declaration; the
proofs are written in a readable step-by-step style.
-/

open Filter Set Function

open scoped symmDiff

namespace BetaFilterBasic

universe u v w x y u_2

/-! ------------------------------------------------------------------
## U234 · `Filter.EventuallyEq.mul_right` (source line 1045)
Eventually equal functions remain eventually equal after right
multiplication by a fixed function. -/

theorem Filter.EventuallyEq.mul_right {α : Type u} {β : Type v} {l : Filter α} [Mul β]
    {f₁ f₂ f₃ : α → β} (h : f₁ =ᶠ[l] f₂) : f₁ * f₃ =ᶠ[l] f₂ * f₃ := by
  filter_upwards [h] with x hx
  show f₁ x * f₃ x = f₂ x * f₃ x
  rw [hx]

/-! ## U235 · `Filter.EventuallyEq.const_smul` (source line 1049)
Left multiplication by a constant preserves eventual equality. -/

theorem Filter.EventuallyEq.const_smul {α : Type u} {β : Type v} {γ : Type u_2} [SMul γ β]
    {f g : α → β} {l : Filter α} (h : f =ᶠ[l] g) (c : γ) : c • f =ᶠ[l] c • g := by
  filter_upwards [h] with x hx
  show c • f x = c • g x
  rw [hx]

/-! ## U236 · `Filter.EventuallyEq.const_vadd` (source line 1049)
Left addition by a constant vector preserves eventual equality. -/

theorem Filter.EventuallyEq.const_vadd {α : Type u} {β : Type v} {γ : Type u_2} [VAdd γ β]
    {f g : α → β} {l : Filter α} (h : f =ᶠ[l] g) (c : γ) : c +ᵥ f =ᶠ[l] c +ᵥ g := by
  filter_upwards [h] with x hx
  show c +ᵥ f x = c +ᵥ g x
  rw [hx]

/-! ## U237 · `Filter.EventuallyEq.fun_const_smul` (source line 1049)
Fun-version of `const_smul`: the lambda `i ↦ c • f i` is eventually equal
to `i ↦ c • g i`. -/

theorem Filter.EventuallyEq.fun_const_smul {α : Type u} {β : Type v} {γ : Type u_2} [SMul γ β]
    {f g : α → β} {l : Filter α} (h : f =ᶠ[l] g) (c : γ) :
    (fun i => c • f i) =ᶠ[l] fun i => c • g i := by
  filter_upwards [h] with x hx
  show c • f x = c • g x
  rw [hx]

/-! ## U238 · `Filter.EventuallyEq.fun_const_vadd` (source line 1049)
Fun-version of `const_vadd`. -/

theorem Filter.EventuallyEq.fun_const_vadd {α : Type u} {β : Type v} {γ : Type u_2} [VAdd γ β]
    {f g : α → β} {l : Filter α} (h : f =ᶠ[l] g) (c : γ) :
    (fun i => c +ᵥ f i) =ᶠ[l] fun i => c +ᵥ g i := by
  filter_upwards [h] with x hx
  show c +ᵥ f x = c +ᵥ g x
  rw [hx]

/-! ## U239 · `Filter.EventuallyEq.fun_pow_const` (source line 1049)
Fun-version of `pow_const`: taking a fixed power commutes with eventual
equality pointwise. -/

theorem Filter.EventuallyEq.fun_pow_const {α : Type u} {β : Type v} {γ : Type u_2} [Pow β γ]
    {f g : α → β} {l : Filter α} (h : f =ᶠ[l] g) (c : γ) :
    (fun i => f i ^ c) =ᶠ[l] fun i => g i ^ c := by
  filter_upwards [h] with x hx
  show f x ^ c = g x ^ c
  rw [hx]

/-! ## U240 · `Filter.EventuallyEq.pow_const` (source line 1049)
Taking a fixed pointwise power preserves eventual equality. -/

theorem Filter.EventuallyEq.pow_const {α : Type u} {β : Type v} {γ : Type u_2} [Pow β γ]
    {f g : α → β} {l : Filter α} (h : f =ᶠ[l] g) (c : γ) :
    f ^ c =ᶠ[l] g ^ c := by
  filter_upwards [h] with x hx
  show f x ^ c = g x ^ c
  rw [hx]

/-! ## U241 · `Filter.EventuallyEq.fun_inv` (source line 1054)
Fun-version of `inv`. -/

theorem Filter.EventuallyEq.fun_inv {α : Type u} {β : Type v} [Inv β] {f g : α → β}
    {l : Filter α} (h : f =ᶠ[l] g) :
    (fun i => (f i)⁻¹) =ᶠ[l] fun i => (g i)⁻¹ := by
  filter_upwards [h] with x hx
  rw [hx]

/-! ## U242 · `Filter.EventuallyEq.fun_neg` (source line 1054)
Fun-version of `neg`. -/

theorem Filter.EventuallyEq.fun_neg {α : Type u} {β : Type v} [Neg β] {f g : α → β}
    {l : Filter α} (h : f =ᶠ[l] g) :
    (fun i => -f i) =ᶠ[l] fun i => -g i := by
  filter_upwards [h] with x hx
  show -f x = -g x
  rw [hx]

/-! ## U243 · `Filter.EventuallyEq.inv` (source line 1054)
Pointwise inversion preserves eventual equality. -/

theorem Filter.EventuallyEq.inv {α : Type u} {β : Type v} [Inv β] {f g : α → β}
    {l : Filter α} (h : f =ᶠ[l] g) : f⁻¹ =ᶠ[l] g⁻¹ := by
  filter_upwards [h] with x hx
  show (f x)⁻¹ = (g x)⁻¹
  rw [hx]

/-! ## U244 · `Filter.EventuallyEq.neg` (source line 1054)
Pointwise negation preserves eventual equality. -/

theorem Filter.EventuallyEq.neg {α : Type u} {β : Type v} [Neg β] {f g : α → β}
    {l : Filter α} (h : f =ᶠ[l] g) : -f =ᶠ[l] -g := by
  filter_upwards [h] with x hx
  show -f x = -g x
  rw [hx]

/-! ## U245 · `Filter.EventuallyEq.div` (source line 1058)
Pointwise division of eventual equalities. -/

theorem Filter.EventuallyEq.div {α : Type u} {β : Type v} [Div β] {f f' g g' : α → β}
    {l : Filter α} (h : f =ᶠ[l] g) (h' : f' =ᶠ[l] g') : f / f' =ᶠ[l] g / g' := by
  filter_upwards [h, h'] with x hx hx'
  show f x / f' x = g x / g' x
  rw [hx, hx']

/-! ## U246 · `Filter.EventuallyEq.fun_div` (source line 1058)
Fun-version of `div`. -/

theorem Filter.EventuallyEq.fun_div {α : Type u} {β : Type v} [Div β] {f f' g g' : α → β}
    {l : Filter α} (h : f =ᶠ[l] g) (h' : f' =ᶠ[l] g') :
    (fun i => f i / f' i) =ᶠ[l] fun i => g i / g' i := by
  filter_upwards [h, h'] with x hx hx'
  rw [hx, hx']

/-! ## U247 · `Filter.EventuallyEq.fun_sub` (source line 1058)
Fun-version of `sub`. -/

theorem Filter.EventuallyEq.fun_sub {α : Type u} {β : Type v} [Sub β] {f f' g g' : α → β}
    {l : Filter α} (h : f =ᶠ[l] g) (h' : f' =ᶠ[l] g') :
    (fun i => f i - f' i) =ᶠ[l] fun i => g i - g' i := by
  filter_upwards [h, h'] with x hx hx'
  rw [hx, hx']

/-! ## U248 · `Filter.EventuallyEq.sub` (source line 1058)
Pointwise subtraction of eventual equalities. -/

theorem Filter.EventuallyEq.sub {α : Type u} {β : Type v} [Sub β] {f f' g g' : α → β}
    {l : Filter α} (h : f =ᶠ[l] g) (h' : f' =ᶠ[l] g') : f - f' =ᶠ[l] g - g' := by
  filter_upwards [h, h'] with x hx hx'
  show f x - f' x = g x - g' x
  rw [hx, hx']

/-! ## U249 · `Filter.EventuallyEq.smul` (source line 1063)
Pointwise scalar multiplication of eventual equalities. -/

theorem Filter.EventuallyEq.smul {α : Type u} {β : Type v} {𝕜 : Type u_2} [SMul 𝕜 β]
    {l : Filter α} {f f' : α → 𝕜} {g g' : α → β} (hf : f =ᶠ[l] f') (hg : g =ᶠ[l] g') :
    (fun x => f x • g x) =ᶠ[l] fun x => f' x • g' x := by
  filter_upwards [hf, hg] with x hx hx'
  rw [hx, hx']

/-! ## U250 · `Filter.EventuallyEq.vadd` (source line 1063)
Pointwise vector addition of eventual equalities. -/

theorem Filter.EventuallyEq.vadd {α : Type u} {β : Type v} {𝕜 : Type u_2} [VAdd 𝕜 β]
    {l : Filter α} {f f' : α → 𝕜} {g g' : α → β} (hf : f =ᶠ[l] f') (hg : g =ᶠ[l] g') :
    (fun x => f x +ᵥ g x) =ᶠ[l] fun x => f' x +ᵥ g' x := by
  filter_upwards [hf, hg] with x hx hx'
  rw [hx, hx']

/-! ## U251 · `Filter.EventuallyEq.fun_star` (source line 1068)
Fun-version of `star`. -/

theorem Filter.EventuallyEq.fun_star {α : Type u} {R : Type u_2} [Star R] {f g : α → R}
    {l : Filter α} (h : f =ᶠ[l] g) :
    (fun i => Star.star (f i)) =ᶠ[l] fun i => Star.star (g i) := by
  filter_upwards [h] with x hx
  show Star.star (f x) = Star.star (g x)
  rw [hx]

/-! ## U252 · `Filter.EventuallyEq.star` (source line 1068)
Applying the star involution pointwise preserves eventual equality. -/

theorem Filter.EventuallyEq.star {α : Type u} {R : Type u_2} [Star R] {f g : α → R}
    {l : Filter α} (h : f =ᶠ[l] g) : Star.star f =ᶠ[l] Star.star g := by
  filter_upwards [h] with x hx
  show Star.star (f x) = Star.star (g x)
  rw [hx]

/-! ## U253 · `Filter.EventuallyEq.sup` (source line 1072)
Pointwise max of eventual equalities. -/

theorem Filter.EventuallyEq.sup {α : Type u} {β : Type v} [Max β] {l : Filter α}
    {f f' g g' : α → β} (hf : f =ᶠ[l] f') (hg : g =ᶠ[l] g') : f ⊔ g =ᶠ[l] f' ⊔ g' := by
  filter_upwards [hf, hg] with x hx hx'
  show f x ⊔ g x = f' x ⊔ g' x
  rw [hx, hx']

/-! ## U254 · `Filter.EventuallyEq.inf` (source line 1077)
Pointwise min of eventual equalities. -/

theorem Filter.EventuallyEq.inf {α : Type u} {β : Type v} [Min β] {l : Filter α}
    {f f' g g' : α → β} (hf : f =ᶠ[l] f') (hg : g =ᶠ[l] g') : f ⊓ g =ᶠ[l] f' ⊓ g' := by
  filter_upwards [hf, hg] with x hx hx'
  show f x ⊓ g x = f' x ⊓ g' x
  rw [hx, hx']

/-! ## U255 · `Filter.EventuallyEq.preimage` (source line 1082)
Taking preimages commutes with eventual equality. -/

theorem Filter.EventuallyEq.preimage {α : Type u} {β : Type v} {l : Filter α} {f g : α → β}
    (h : f =ᶠ[l] g) (s : Set β) : f ⁻¹' s =ᶠ[l] g ⁻¹' s := by
  filter_upwards [h] with x hx
  show (f x ∈ s) = (g x ∈ s)
  rw [hx]

/-! ------------------------------------------------------------------
## Set-level API: `Filter.EventuallyEqSet` (source lines 1087–1138) -/

/-! ## U256 · `Filter.EventuallyEqSet.filter_mono` (source line 1090)
Eventual equality of sets descends to smaller filters. -/

theorem Filter.EventuallyEqSet.filter_mono {α : Type u} {s t : Set α} {l l' : Filter α}
    (h : s =ᶠ[l] t) (hl : l' ≤ l) : s =ᶠ[l'] t :=
  _root_.Filter.EventuallyEq.filter_mono h hl

/-! ## U257 · `Filter.EventuallyEqSet.refl` (source line 1094)
Reflexivity of eventual equality of sets. -/

theorem Filter.EventuallyEqSet.refl {α : Type u} (l : Filter α) (s : Set α) : s =ᶠ[l] s :=
  _root_.Filter.EventuallyEq.refl l s

/-! ## U258 · `Filter.EventuallyEqSet.rfl` (source line 1097)
Reflexivity of eventual equality of sets, with all arguments implicit. -/

theorem Filter.EventuallyEqSet.rfl {α : Type u} {s : Set α} {l : Filter α} : s =ᶠ[l] s :=
  _root_.Filter.EventuallyEqSet.refl l s

/-! ## U259 · `Filter.EventuallyEqSet.of_eq` (source line 1099)
Equal sets are eventually equal. -/

theorem Filter.EventuallyEqSet.of_eq {α : Type u} {s t : Set α} {l : Filter α}
    (h : s = t) : s =ᶠ[l] t := by
  rw [h]

/-! ## U260 · `Filter.EventuallyEqSet.symm` (source line 1101)
Symmetry of eventual equality of sets. -/

theorem Filter.EventuallyEqSet.symm {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) : t =ᶠ[l] s :=
  _root_.Filter.EventuallyEq.symm h

/-! ## U261 · `Filter.EventuallyEqSet.trans` (source line 1104)
Transitivity of eventual equality of sets. -/

theorem Filter.EventuallyEqSet.trans {α : Type u} {s t u : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) (h' : t =ᶠ[l] u) : s =ᶠ[l] u :=
  _root_.Filter.EventuallyEq.trans h h'

/-! ## U262 · `Filter.EventuallyEqSet.instIsTransSet` (source line 1107)
Eventual equality of sets is a transitive relation. -/

theorem Filter.EventuallyEqSet.instIsTransSet {α : Type u} {l : Filter α} :
    IsTrans (Set α) (fun x1 x2 => x1 =ᶠ[l] x2) :=
  ⟨fun _ _ _ h h' => _root_.Filter.EventuallyEqSet.trans h h'⟩

/-! ## U263 · `Filter.EventuallyEqSet.congr_left` (source line 1110)
Congruence on the left of eventual equality of sets. -/

theorem Filter.EventuallyEqSet.congr_left {α : Type u} {s t u : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) : (s =ᶠ[l] u ↔ t =ᶠ[l] u) :=
  _root_.Filter.EventuallyEqSet.congr_left h

/-! ## U264 · `Filter.EventuallyEqSet.congr_right` (source line 1112)
Congruence on the right of eventual equality of sets. -/

theorem Filter.EventuallyEqSet.congr_right {α : Type u} {s t u : Set α} {l : Filter α}
    (h : t =ᶠ[l] u) : (s =ᶠ[l] t ↔ s =ᶠ[l] u) :=
  _root_.Filter.EventuallyEqSet.congr_right h

/-! ## U265 · `Filter.EventuallyEqSet.subset` (source line 1114)
Eventually equal sets are eventually subsets in the forward direction. -/

theorem Filter.EventuallyEqSet.subset {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) : s ≤ᶠ[l] t :=
  _root_.Filter.EventuallyEqSet.subset h

/-! ## U266 · `Filter.EventuallyEqSet.superset` (source line 1116)
Eventually equal sets are eventually subsets in the backward direction. -/

theorem Filter.EventuallyEqSet.superset {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) : t ≤ᶠ[l] s :=
  _root_.Filter.EventuallyEqSet.superset h

/-! ## U267 · `Filter.EventuallyEqSet.inter` (source line 1118)
Intersections of eventual equalities. -/

theorem Filter.EventuallyEqSet.inter {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) {s' t' : Set α} (h' : s' =ᶠ[l] t') : s ∩ s' =ᶠ[l] t ∩ t' :=
  _root_.Filter.EventuallyEqSet.inter h h'

/-! ## U268 · `Filter.EventuallyEqSet.union` (source line 1122)
Unions of eventual equalities. -/

theorem Filter.EventuallyEqSet.union {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) {s' t' : Set α} (h' : s' =ᶠ[l] t') : s ∪ s' =ᶠ[l] t ∪ t' :=
  _root_.Filter.EventuallyEqSet.union h h'

/-! ## U269 · `Filter.EventuallyEqSet.compl` (source line 1126)
Complements of eventually equal sets. -/

theorem Filter.EventuallyEqSet.compl {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) : sᶜ =ᶠ[l] tᶜ :=
  _root_.Filter.EventuallyEqSet.compl h

/-! ## U270 · `Filter.EventuallyEqSet.diff` (source line 1129)
Differences of eventual equalities. -/

theorem Filter.EventuallyEqSet.diff {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) {s' t' : Set α} (h' : s' =ᶠ[l] t') : s \ s' =ᶠ[l] t \ t' :=
  _root_.Filter.EventuallyEqSet.diff h h'

/-! ## U271 · `Filter.EventuallyEqSet.symmDiff` (source line 1133)
Symmetric differences of eventual equalities. -/

theorem Filter.EventuallyEqSet.symmDiff {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) {s' t' : Set α} (h' : s' =ᶠ[l] t') :
    symmDiff s s' =ᶠ[l] symmDiff t t' :=
  _root_.Filter.EventuallyEqSet.symmDiff h h'

/-! ------------------------------------------------------------------
## Deprecated aliases `Filter.EventuallyEq.*` of the set-level API
(source lines 1140–1145) -/

/-! ## U272 · `Filter.EventuallyEq.mem_iff` (source line 1140) -/

theorem Filter.EventuallyEq.mem_iff {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) : ∀ᶠ x in l, x ∈ s ↔ x ∈ t :=
  _root_.Filter.EventuallyEqSet.mem_iff h

/-! ## U273 · `Filter.EventuallyEq.inter` (source line 1141) -/

theorem Filter.EventuallyEq.inter {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) {s' t' : Set α} (h' : s' =ᶠ[l] t') : s ∩ s' =ᶠ[l] t ∩ t' :=
  _root_.Filter.EventuallyEqSet.inter h h'

/-! ## U274 · `Filter.EventuallyEq.union` (source line 1142) -/

theorem Filter.EventuallyEq.union {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) {s' t' : Set α} (h' : s' =ᶠ[l] t') : s ∪ s' =ᶠ[l] t ∪ t' :=
  _root_.Filter.EventuallyEqSet.union h h'

/-! ## U275 · `Filter.EventuallyEq.compl` (source line 1143) -/

theorem Filter.EventuallyEq.compl {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) : sᶜ =ᶠ[l] tᶜ :=
  _root_.Filter.EventuallyEqSet.compl h

/-! ## U276 · `Filter.EventuallyEq.diff` (source line 1144) -/

theorem Filter.EventuallyEq.diff {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) {s' t' : Set α} (h' : s' =ᶠ[l] t') : s \ s' =ᶠ[l] t \ t' :=
  _root_.Filter.EventuallyEqSet.diff h h'

/-! ## U277 · `Filter.EventuallyEq.symmDiff` (source line 1145) -/

theorem Filter.EventuallyEq.symmDiff {α : Type u} {s t : Set α} {l : Filter α}
    (h : s =ᶠ[l] t) {s' t' : Set α} (h' : s' =ᶠ[l] t') :
    symmDiff s s' =ᶠ[l] symmDiff t t' :=
  _root_.Filter.EventuallyEqSet.symmDiff h h'

/-! ------------------------------------------------------------------
## Further API on `EventuallyEq` of sets and functions (source lines
1147–1206) -/

/-! ## U278 · `Filter.eventuallyEqSet_comm` (source line 1147) -/

theorem Filter.eventuallyEqSet_comm {α : Type u} {s t : Set α} {l : Filter α} :
    s =ᶠ[l] t ↔ t =ᶠ[l] s :=
  ⟨fun h => _root_.Filter.EventuallyEqSet.symm h, fun h => _root_.Filter.EventuallyEqSet.symm h⟩

/-! ## U279 · `Filter.inter_eventuallyEqSet_left` (source line 1150) -/

theorem Filter.inter_eventuallyEqSet_left {α : Type u} {s t : Set α} {l : Filter α} :
    s ∩ t =ᶠ[l] s ↔ ∀ᶠ x in l, x ∈ s → x ∈ t :=
  _root_.Filter.inter_eventuallyEqSet_left

/-! ## U280 · `Filter.inter_eventuallyEq_left` (source line 1154) -/

theorem Filter.inter_eventuallyEq_left {α : Type u} {s t : Set α} {l : Filter α} :
    s ∩ t =ᶠ[l] s ↔ ∀ᶠ x in l, x ∈ s → x ∈ t :=
  _root_.Filter.inter_eventuallyEqSet_left

/-! ## U281 · `Filter.inter_eventuallyEqSet_right` (source line 1156) -/

theorem Filter.inter_eventuallyEqSet_right {α : Type u} {s t : Set α} {l : Filter α} :
    s ∩ t =ᶠ[l] t ↔ ∀ᶠ x in l, x ∈ t → x ∈ s :=
  _root_.Filter.inter_eventuallyEqSet_right

/-! ## U282 · `Filter.inter_eventuallyEq_right` (source line 1160) -/

theorem Filter.inter_eventuallyEq_right {α : Type u} {s t : Set α} {l : Filter α} :
    s ∩ t =ᶠ[l] t ↔ ∀ᶠ x in l, x ∈ t → x ∈ s :=
  _root_.Filter.inter_eventuallyEqSet_right

/-! ## U283 · `Filter.eventuallyEq_principal` (source line 1162) -/

theorem Filter.eventuallyEq_principal {α : Type u} {β : Type v} {s : Set α} {f g : α → β} :
    f =ᶠ[Filter.principal s] g ↔ Set.EqOn f g s :=
  Iff.rfl

/-! ## U284 · `Filter.eventuallyEq_inf_principal_iff` (source line 1166) -/

theorem Filter.eventuallyEq_inf_principal_iff {α : Type u} {β : Type v} {F : Filter α}
    {s : Set α} {f g : α → β} :
    f =ᶠ[F ⊓ Filter.principal s] g ↔ ∀ᶠ x in F, x ∈ s → f x = g x :=
  _root_.Filter.eventually_inf_principal

/-! ## U285 · `Filter.EventuallyEq.sub_eq` (source line 1170) -/

theorem Filter.EventuallyEq.sub_eq {α : Type u} {β : Type v} [AddGroup β] {f g : α → β}
    {l : Filter α} (h : f =ᶠ[l] g) : f - g =ᶠ[l] 0 :=
  _root_.Filter.EventuallyEq.sub_eq h

/-! ## U286 · `Filter.eventuallyEq_iff_sub` (source line 1173) -/

theorem Filter.eventuallyEq_iff_sub {α : Type u} {β : Type v} [AddGroup β] {f g : α → β}
    {l : Filter α} : f =ᶠ[l] g ↔ f - g =ᶠ[l] 0 :=
  _root_.Filter.eventuallyEq_iff_sub

/-! ## U287 · `Filter.eventuallyEq_iff_all_subsets` (source line 1177) -/

theorem Filter.eventuallyEq_iff_all_subsets {α : Type u} {β : Type v} {f g : α → β}
    {l : Filter α} :
    f =ᶠ[l] g ↔ ∀ s : Set α, ∀ᶠ x in l, x ∈ s → f x = g x :=
  _root_.Filter.eventuallyEq_iff_all_subsets

/-! ## U288 · `Filter.EventuallyLE.congr` (source line 1185) -/

theorem Filter.EventuallyLE.congr {α : Type u} {β : Type v} [LE β] {l : Filter α}
    {f f' g g' : α → β} (H : f ≤ᶠ[l] g) (hf : f =ᶠ[l] f') (hg : g =ᶠ[l] g') :
    f' ≤ᶠ[l] g' :=
  _root_.Filter.EventuallyLE.congr H hf hg

/-! ## U289 · `Filter.eventuallyLE_congr` (source line 1190) -/

theorem Filter.eventuallyLE_congr {α : Type u} {β : Type v} [LE β] {l : Filter α}
    {f f' g g' : α → β} (hf : f =ᶠ[l] f') (hg : g =ᶠ[l] g') :
    (f ≤ᶠ[l] g ↔ f' ≤ᶠ[l] g') :=
  _root_.Filter.eventuallyLE_congr hf hg

/-! ## U290 · `Filter.eventuallyLE_iff_all_subsets` (source line 1195) -/

theorem Filter.eventuallyLE_iff_all_subsets {α : Type u} {β : Type v} [LE β] {f g : α → β}
    {l : Filter α} :
    f ≤ᶠ[l] g ↔ ∀ s : Set α, ∀ᶠ x in l, x ∈ s → f x ≤ g x :=
  _root_.Filter.eventuallyLE_iff_all_subsets

/-! ## U291 · `Filter.EventuallyEq.ge` (source line 1206) -/

theorem Filter.EventuallyEq.ge {α : Type u} {β : Type v} [Preorder β] {l : Filter α}
    {f g : α → β} (h : f =ᶠ[l] g) : g ≤ᶠ[l] f :=
  _root_.Filter.EventuallyEq.ge h

/-! ## U292 · `Filter.EventuallyEq.le` (source line 1206) -/

theorem Filter.EventuallyEq.le {α : Type u} {β : Type v} [Preorder β] {l : Filter α}
    {f g : α → β} (h : f =ᶠ[l] g) : f ≤ᶠ[l] g :=
  _root_.Filter.EventuallyEq.le h

end BetaFilterBasic
