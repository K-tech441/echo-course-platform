import Mathlib.Order.Filter.Defs

/-!
# BetaFilterDefs: readable local proof scripts

Source module: `Mathlib.Order.Filter.Defs`
(`Mathlib/Order/Filter/Defs.lean`, 567 lines).

Every source declaration group of that module (except the structure `Filter`
itself, which is the imported structure) is rewritten below in the local
namespace `BetaFilterDefs`, with the *same formal statement* as the source
declaration and a readable proof script.  The only module imported is the
source module.

Notes:
* `Filter` itself is not redefined locally (it is the imported structure); the
  unit U001 is documentation only.
* The local class `NeBot` is a copy of `Filter.NeBot` for documentation.  The
  local statement `neBot_iff` mentions the source class `Filter.NeBot` so that
  its type is definitionally equal to the source statement.
* Explicit `Filter.xxx` / `BetaFilterDefs.xxx` qualifiers are used where dot
  notation or duplicate instances could be ambiguous.
-/

open Set

namespace BetaFilterDefs

variable {α β : Type*} {f g : Filter α} {s t : Set α}

/-! ## U001 · `Filter` (source line 74) — imported structure, no restatement -/

/-! ## U002 · `Filter.filter_eq` (source line 88)

Two filters with the same underlying family of sets are equal. -/

theorem filter_eq : ∀ {f g : Filter α}, f.sets = g.sets → f = g
  | ⟨_, _, _, _⟩, ⟨_, _, _, _⟩, rfl => rfl

/-! ## U003 · `Filter.instMembership` (source line 92)

`s ∈ f` means `s ∈ f.sets`. -/

instance instMembership : Membership (Set α) (Filter α) :=
  ⟨fun F U => U ∈ F.sets⟩

/-! ## U004 · `Filter.ext` (source line 95)

Extensionality: two filters are equal if they have the same sets. -/

@[ext]
protected theorem ext (h : ∀ s, s ∈ f ↔ s ∈ g) : f = g :=
  filter_eq <| Set.ext h

/-! ## U005 · `Filter.mem_mk` (source line 98)

Membership in a filter built by `Filter.mk`. -/

@[simp]
protected theorem mem_mk {t : Set (Set α)} {h₁ h₂ h₃} :
    s ∈ Filter.mk t h₁ h₂ h₃ ↔ s ∈ t :=
  Iff.rfl

/-! ## U006 · `Filter.mem_sets` (source line 102) -/

@[simp]
protected theorem mem_sets : s ∈ f.sets ↔ s ∈ f :=
  Iff.rfl

/-! ## U007 · `Filter.univ_mem` (source line 106) -/

@[simp]
theorem univ_mem : univ ∈ f :=
  f.univ_sets

/-! ## U008 · `Filter.mem_of_superset` (source line 110) -/

@[gcongr]
theorem mem_of_superset {x y : Set α} (hx : x ∈ f) (hxy : x ⊆ y) : y ∈ f :=
  f.sets_of_superset hx hxy

/-! ## U009 · `Filter.univ_mem'` (source line 113) -/

theorem univ_mem' (h : ∀ a, a ∈ s) : s ∈ f :=
  mem_of_superset univ_mem fun x _ => h x

/-! ## U010 · `Filter.inter_mem` (source line 116) -/

theorem inter_mem (hs : s ∈ f) (ht : t ∈ f) : s ∩ t ∈ f :=
  f.inter_sets hs ht

/-! ## U011 · `Filter.mp_mem` (source line 119) -/

theorem mp_mem (hs : s ∈ f) (h : { x | x ∈ s → x ∈ t } ∈ f) : t ∈ f :=
  mem_of_superset (inter_mem hs h) fun _ ⟨h₁, h₂⟩ => h₂ h₁

/-! ## U012 · `Filter.copy` (source line 123)

Override the `sets` field of a filter with an equivalent family. -/

protected def copy (f : Filter α) (S : Set (Set α)) (hmem : ∀ s, s ∈ S ↔ s ∈ f) : Filter α where
  sets := S
  univ_sets := (hmem _).2 univ_mem
  sets_of_superset h hsub := (hmem _).2 <| mem_of_superset ((hmem _).1 h) hsub
  inter_sets h₁ h₂ := (hmem _).2 <| inter_mem ((hmem _).1 h₁) ((hmem _).1 h₂)

/-! ## U013 · `Filter.mem_copy` (source line 129) -/

@[simp] theorem mem_copy {S hmem} : s ∈ f.copy S hmem ↔ s ∈ S := Iff.rfl

/-! ## U014 · `Filter.comk` (source line 134)

Build a filter from a property of sets that is stable under binary unions and
downward closed; a set belongs iff its complement satisfies the property. -/

def comk (p : Set α → Prop) (he : p ∅) (hmono : ∀ t, p t → ∀ s ⊆ t, p s)
    (hunion : ∀ s, p s → ∀ t, p t → p (s ∪ t)) : Filter α where
  sets := {t | p tᶜ}
  univ_sets := by simpa
  sets_of_superset := fun ht₁ ht => hmono _ ht₁ _ (compl_subset_compl.2 ht)
  inter_sets := fun ht₁ ht₂ => by simp [compl_inter, hunion _ ht₁ _ ht₂]

/-! ## U015 · `Filter.mem_comk` (source line 142) -/

@[simp]
lemma mem_comk {p : Set α → Prop} {he hmono hunion s} :
    s ∈ comk p he hmono hunion ↔ p sᶜ :=
  Iff.rfl

/-! ## U016 · `Filter.principal` (source line 147)

The principal filter of `s` is the family of all supersets of `s`. -/

def principal (s : Set α) : Filter α where
  sets := { t | s ⊆ t }
  univ_sets := subset_univ s
  sets_of_superset hx := Subset.trans hx
  inter_sets := subset_inter

/-! ## U017 · `Filter.mem_principal` (source line 156) -/

@[simp] theorem mem_principal : s ∈ principal t ↔ t ⊆ s := Iff.rfl

/-! ## U018 · `Filter.instPure` (source line 160)

`pure x` is the filter of all sets containing `x`. -/

instance instPure : Pure Filter where
  pure x := Filter.copy (principal {x}) {s | x ∈ s} fun _ => by simp

/-! ## U019 · `Filter.mem_pure` (source line 164) -/

@[simp]
theorem mem_pure {a : α} {s : Set α} : s ∈ (pure a : Filter α) ↔ a ∈ s :=
  Iff.rfl

/-! ## U020 · `Filter.ker` (source line 168) -/

def ker (f : Filter α) : Set α := ⋂₀ f.sets

/-! ## U021 · `Filter.join` (source line 171)

Join of a filter of filters: `s` belongs iff the filters containing `s` form a
set in the outer filter. -/

def join (f : Filter (Filter α)) : Filter α where
  sets := { s | { t : Filter α | s ∈ t } ∈ f }
  univ_sets := by simp only [mem_ofPred_eq, univ_mem, ofPred_true]
  sets_of_superset hx xy := mem_of_superset hx fun f h => mem_of_superset h xy
  inter_sets hx hy := mem_of_superset (inter_mem hx hy) fun f ⟨h₁, h₂⟩ => inter_mem h₁ h₂

/-! ## U022 · `Filter.mem_join` (source line 178) -/

@[simp]
theorem mem_join {s : Set α} {f : Filter (Filter α)} : s ∈ join f ↔ { t | s ∈ t } ∈ f :=
  Iff.rfl

/-! ## U023 · `Filter.instPartialOrder` (source line 181)

`f ≤ g` iff every set of `g` belongs to `f`. -/

instance instPartialOrder : PartialOrder (Filter α) where
  le f g := ∀ ⦃U : Set α⦄, U ∈ g → U ∈ f
  le_antisymm a b h₁ h₂ := filter_eq <| Subset.antisymm h₂ h₁
  le_refl a := Subset.rfl
  le_trans a b c h₁ h₂ := Subset.trans h₂ h₁

/-! ## U024 · `Filter.le_def` (source line 187) -/

theorem le_def : f ≤ g ↔ ∀ x ∈ g, x ∈ f :=
  Iff.rfl

/-! ## U025 · `Filter.instSupSet` (source line 190) -/

instance instSupSet : SupSet (Filter α) where
  sSup S := join (principal S)

/-! ## U026 · `Filter.mem_sSup` (source line 193) -/

@[simp] theorem mem_sSup {S : Set (Filter α)} : s ∈ sSup S ↔ ∀ f ∈ S, s ∈ f := Iff.rfl

/-! ## U027 · `Filter.sInf` (source line 199) -/

@[irreducible]
protected def sInf (s : Set (Filter α)) : Filter α := sSup (lowerBounds s)

/-! ## U028 · `Filter.instInfSet` (source line 201) -/

instance instInfSet : InfSet (Filter α) where
  sInf := BetaFilterDefs.sInf

/-! ## U029 · `Filter.sSup_lowerBounds` (source line 204) -/

protected theorem sSup_lowerBounds (s : Set (Filter α)) : sSup (lowerBounds s) = sInf s := by
  simp [sInf, BetaFilterDefs.sInf]

/-! ## U030 · `Filter.instTop` (source line 207) -/

instance instTop : Top (Filter α) where
  top := Filter.copy (sSup (Set.range pure)) {s | ∀ x, x ∈ s} <| by simp

/-! ## U031 · `Filter.mem_top_iff_forall` (source line 210) -/

theorem mem_top_iff_forall {s : Set α} : s ∈ (⊤ : Filter α) ↔ ∀ x, x ∈ s :=
  Iff.rfl

/-! ## U032 · `Filter.mem_top` (source line 214) -/

@[simp]
theorem mem_top {s : Set α} : s ∈ (⊤ : Filter α) ↔ s = univ := by
  rw [mem_top_iff_forall, eq_univ_iff_forall]

/-! ## U033 · `Filter.instBot` (source line 217) -/

instance instBot : Bot (Filter α) where
  bot := Filter.copy (sSup ∅) univ <| by simp

/-! ## U034 · `Filter.mem_bot` (source line 221) -/

@[simp]
theorem mem_bot {s : Set α} : s ∈ (⊥ : Filter α) :=
  trivial

/-! ## U035 · `Filter.instInf` (source line 226)

Infimum of two filters: generated by intersections of their sets. -/

instance instInf : Min (Filter α) :=
  ⟨fun f g : Filter α =>
    { sets := { s | ∃ a ∈ f, ∃ b ∈ g, s = a ∩ b }
      univ_sets := ⟨_, univ_mem, _, univ_mem, by simp⟩
      sets_of_superset := by
        rintro x y ⟨a, ha, b, hb, rfl⟩ xy
        refine ⟨a ∪ y, mem_of_superset ha subset_union_left, b ∪ y,
          mem_of_superset hb subset_union_left, ?_⟩
        rw [← inter_union_distrib_right, union_eq_self_of_subset_left xy]
      inter_sets := by
        rintro x y ⟨a, ha, b, hb, rfl⟩ ⟨c, hc, d, hd, rfl⟩
        refine ⟨a ∩ c, inter_mem ha hc, b ∩ d, inter_mem hb hd, ?_⟩
        ac_rfl }⟩

/-! ## U036 · `Filter.instSup` (source line 241)

Supremum of two filters: the sets belonging to both. -/

instance instSup : Max (Filter α) where
  max f g := Filter.copy (sSup {f, g}) {s | s ∈ f ∧ s ∈ g} <| by simp

/-! ## U037 · `Filter.instSDiff` (source line 246)

Relative complement of filters. -/

instance instSDiff : SDiff (Filter α) where
  sdiff f g := {
    sets := {s | ∀ ⦃t⦄, t ∈ g → s ⊆ t → t ∈ f}
    univ_sets := by simp +contextual
    sets_of_superset hx hxy t ht hyt := hx ht (hxy.trans hyt)
    inter_sets hx hy t htg ht := by
      rw [← union_eq_right.2 ht, inter_union_distrib_right]
      apply inter_mem
      · exact hx (mem_of_superset htg subset_union_right) subset_union_left
      · exact hy (mem_of_superset htg subset_union_right) subset_union_left
  }

/-! ## U038 · `Filter.instHNot` (source line 259)

Heyting negation of a filter: the principal filter of the complement of its
kernel. -/

instance instHNot : HNot (Filter α) where
  hnot f := principal (ker f)ᶜ

/-! ## U039 · `Filter.mem_sdiff` (source line 262) -/

theorem mem_sdiff : s ∈ f \ g ↔ ∀ t ∈ g, s ⊆ t → t ∈ f := Iff.rfl

/-! ## U040 · `Filter.hnot_def` (source line 264) -/

protected theorem hnot_def : ￢f = principal (ker f)ᶜ := rfl

/-! ## U041 · `Filter.NeBot` (source line 270) — local class copy for documentation
(`Filter.NeBot` itself is the imported class; see `neBot_iff` below). -/

class NeBot (f : Filter α) : Prop where
  ne' : f ≠ ⊥

/-! ## U042 · `Filter.neBot_iff` (source line 275) -/

@[push ←]
theorem neBot_iff {f : Filter α} : Filter.NeBot f ↔ f ≠ ⊥ :=
  ⟨fun h => h.1, fun h => ⟨h⟩⟩

/-! ## U043 · `Filter.Eventually` (source line 280) -/

protected def Eventually (p : α → Prop) (f : Filter α) : Prop :=
  { x | p x } ∈ f

/-! ## U044 · `Filter.Frequently` (source line 288) -/

protected def Frequently (p : α → Prop) (f : Filter α) : Prop :=
  ¬∀ᶠ x in f, ¬p x

/-! ## U045 · `Filter.EventuallyEq` (source line 296) -/

def EventuallyEq (l : Filter α) (f g : α → β) : Prop :=
  ∀ᶠ x in l, f x = g x

/-! ## U046 · `Filter.EventuallyLE` (source line 301) -/

@[to_dual self (reorder := f g)]
def EventuallyLE [LE β] (l : Filter α) (f g : α → β) : Prop :=
  ∀ᶠ x in l, f x ≤ g x

/-! ## U047 · `Filter.EventuallyEqSet` (source line 309) -/

def EventuallyEqSet (l : Filter α) (s t : Set α) : Prop :=
  EventuallyEq l (fun x => x ∈ s) (fun x => x ∈ t)

/-! ## U048 · `Filter.EventuallySubset` (source line 317) -/

def EventuallySubset (l : Filter α) (s t : Set α) : Prop :=
  EventuallyLE l (fun x => x ∈ s) (fun x => x ∈ t)

/-! ## U049 · `Filter.map` (source line 412) -/

def map (m : α → β) (f : Filter α) : Filter β where
  sets := preimage m ⁻¹' f.sets
  univ_sets := univ_mem
  sets_of_superset hs st := mem_of_superset hs fun _x hx => st hx
  inter_sets hs ht := inter_mem hs ht

/-! ## U050 · `Filter.Tendsto` (source line 421) -/

def Tendsto (f : α → β) (l₁ : Filter α) (l₂ : Filter β) :=
  BetaFilterDefs.map f l₁ ≤ l₂

/-! ## U051 · `Filter.comap` (source line 432) -/

def comap (m : α → β) (f : Filter β) : Filter α where
  sets := { s | ∃ t ∈ f, m ⁻¹' t ⊆ s }
  univ_sets := ⟨univ, univ_mem, subset_univ _⟩
  sets_of_superset := fun ⟨a', ha', ma'a⟩ ab => ⟨a', ha', ma'a.trans ab⟩
  inter_sets := fun ⟨a', ha₁, ha₂⟩ ⟨b', hb₁, hb₂⟩ =>
    ⟨a' ∩ b', inter_mem ha₁ hb₁, inter_subset_inter ha₂ hb₂⟩

/-! ## U052 · `Filter.coprod` (source line 440) -/

protected def coprod (f : Filter α) (g : Filter β) : Filter (α × β) :=
  BetaFilterDefs.comap Prod.fst f ⊔ BetaFilterDefs.comap Prod.snd g

/-! ## U053 · `Filter.instSProd` (source line 445) -/

instance instSProd : SProd (Filter α) (Filter β) (Filter (α × β)) where
  sprod f g := BetaFilterDefs.comap Prod.fst f ⊓ BetaFilterDefs.comap Prod.snd g

/-! ## U054 · `Filter.prod_eq_inf` (source line 448) -/

theorem prod_eq_inf (f : Filter α) (g : Filter β) :
    f ×ˢ g = BetaFilterDefs.comap Prod.fst f ⊓ BetaFilterDefs.comap Prod.snd g :=
  rfl

/-! ## U055 · `Filter.pi` (source line 452) -/

def pi {ι : Type*} {α : ι → Type*} (f : ∀ i, Filter (α i)) : Filter (∀ i, α i) :=
  ⨅ i, BetaFilterDefs.comap (Function.eval i) (f i)

/-! ## U056 · `Filter.bind` (source line 459) -/

def bind (f : Filter α) (m : α → Filter β) : Filter β :=
  BetaFilterDefs.join (BetaFilterDefs.map m f)

/-! ## U057 · `Filter.seq` (source line 463) -/

def seq (f : Filter (α → β)) (g : Filter α) : Filter β where
  sets := { s | ∃ u ∈ f, ∃ t ∈ g, ∀ m ∈ u, ∀ x ∈ t, (m : α → β) x ∈ s }
  univ_sets := ⟨univ, univ_mem, univ, univ_mem, fun _ _ _ _ => trivial⟩
  sets_of_superset := fun ⟨t₀, t₁, h₀, h₁, h⟩ hst =>
    ⟨t₀, t₁, h₀, h₁, fun _ hx _ hy => hst <| h _ hx _ hy⟩
  inter_sets := fun ⟨t₀, ht₀, t₁, ht₁, ht⟩ ⟨u₀, hu₀, u₁, hu₁, hu⟩ =>
    ⟨t₀ ∩ u₀, inter_mem ht₀ hu₀, t₁ ∩ u₁, inter_mem ht₁ hu₁, fun _ ⟨hx₀, hx₁⟩ _ ⟨hy₀, hy₁⟩ =>
      ⟨ht _ hx₀ _ hy₀, hu _ hx₁ _ hy₁⟩⟩

/-! ## U058 · `Filter.curry` (source line 476) -/

def curry (f : Filter α) (g : Filter β) : Filter (α × β) :=
  BetaFilterDefs.bind f fun a => BetaFilterDefs.map (a, ·) g

/-! ## U059 · `Filter.instBind` (source line 479) -/

instance instBind : Bind Filter :=
  ⟨@BetaFilterDefs.bind⟩

/-! ## U060 · `Filter.instFunctor` (source line 482) -/

instance instFunctor : Functor Filter where
  map := @BetaFilterDefs.map

/-! ## U061 · `Filter.lift` (source line 486) -/

protected def lift (f : Filter α) (g : Set α → Filter β) :=
  ⨅ s ∈ f, g s

/-! ## U062 · `Filter.lift'` (source line 491) -/

protected def lift' (f : Filter α) (h : Set α → Set β) :=
  BetaFilterDefs.lift f (principal ∘ h)

/-! ## U063 · `Filter.IsBounded` (source line 497) -/

def IsBounded (r : α → α → Prop) (f : Filter α) :=
  ∃ b, ∀ᶠ x in f, r x b

/-! ## U064 · `Filter.IsBoundedUnder` (source line 502) -/

def IsBoundedUnder (r : α → α → Prop) (f : Filter β) (u : β → α) :=
  BetaFilterDefs.IsBounded r (BetaFilterDefs.map u f)

/-! ## U065 · `Filter.IsCobounded` (source line 515) -/

def IsCobounded (r : α → α → Prop) (f : Filter α) :=
  ∃ b, ∀ a, (∀ᶠ x in f, r x a) → r b a

/-! ## U066 · `Filter.IsCoboundedUnder` (source line 521) -/

def IsCoboundedUnder (r : α → α → Prop) (f : Filter β) (u : β → α) :=
  BetaFilterDefs.IsCobounded r (BetaFilterDefs.map u f)

end BetaFilterDefs
