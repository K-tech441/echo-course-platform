import Mathlib.Order.Filter.Basic

/-!
# BetaFilterBasic · Part 1 (U001–U058)

Local restatements of the first 58 units of `Mathlib.Order.Filter.Basic`
(source lines 79–312), in the local namespace `BetaFilterBasic.Filter`.
Every declaration below has the same type as the corresponding source
declaration.  Theorem statements mention the *source* (root `Filter`)
constants; the `def`/`instance` units define local copies whose types
match the source ones.
-/

open Function Set Order
open scoped symmDiff

namespace BetaFilterBasic

universe u v w x y u_2

namespace Filter

variable {α : Type u} {f g : Filter α} {s t : Set α}

/-! ## U001 · `Filter.inhabitedMem` (source line 79) -/

instance inhabitedMem : Inhabited { s : Set α // s ∈ f } :=
  ⟨⟨univ, f.univ_sets⟩⟩

/-! ## U002 · `Filter.filter_eq_iff` (source line 82) -/

theorem filter_eq_iff : f = g ↔ f.sets = g.sets :=
  ⟨congr_arg _, _root_.Filter.filter_eq⟩

/-! ## U003 · `Filter.sets_subset_sets` (source line 85) -/

theorem sets_subset_sets : f.sets ⊆ g.sets ↔ g ≤ f := .rfl

/-! ## U004 · `Filter.sets_ssubset_sets` (source line 86) -/

theorem sets_ssubset_sets : f.sets ⊂ g.sets ↔ g < f := .rfl

/-! ## U005 · `Filter.coext` (source line 88) -/

protected theorem coext (h : ∀ s : Set α, sᶜ ∈ f ↔ sᶜ ∈ g) : f = g :=
  _root_.Filter.ext <| compl_surjective.forall.2 h

/-! ## U006 · `Filter.instTransSetMem` (source line 93, anonymous instance) -/

instance instTransSetMem : Trans (· ⊇ ·) ((· ∈ ·) : Set α → Filter α → Prop) (· ∈ ·) where
  trans h₁ h₂ := _root_.Filter.mem_of_superset h₂ h₁

/-! ## U007 · `Filter.instTransSetMem_1` (source line 96, anonymous instance) -/

instance instTransSetMem_1 :
    Trans Membership.mem (· ⊆ ·) (Membership.mem : Filter α → Set α → Prop) where
  trans h₁ h₂ := _root_.Filter.mem_of_superset h₁ h₂

/-! ## U008 · `Filter.inter_mem_iff` (source line 99) -/

theorem inter_mem_iff {s t : Set α} : s ∩ t ∈ f ↔ s ∈ f ∧ t ∈ f :=
  ⟨fun h => ⟨_root_.Filter.mem_of_superset h inter_subset_left,
      _root_.Filter.mem_of_superset h inter_subset_right⟩,
    and_imp.2 _root_.Filter.inter_mem⟩

/-! ## U009 · `Filter.sdiff_mem` (source line 104) -/

theorem sdiff_mem {s t : Set α} (hs : s ∈ f) (ht : tᶜ ∈ f) : s \ t ∈ f :=
  _root_.Filter.inter_mem hs ht

/-! ## U010 · `Filter.diff_mem` (source line 107, deprecated alias) -/

theorem diff_mem {s t : Set α} (hs : s ∈ f) (ht : tᶜ ∈ f) : s \ t ∈ f :=
  _root_.Filter.sdiff_mem hs ht

/-! ## U011 · `Filter.congr_sets` (source line 109) -/

theorem congr_sets (h : { x | x ∈ s ↔ x ∈ t } ∈ f) : s ∈ f ↔ t ∈ f :=
  ⟨fun hs => _root_.Filter.mp_mem hs (_root_.Filter.mem_of_superset h fun _ => Iff.mp),
    fun hs => _root_.Filter.mp_mem hs (_root_.Filter.mem_of_superset h fun _ => Iff.mpr)⟩

/-! ## U012 · `Filter.sets_injective` (source line 113) -/

theorem sets_injective : Injective (_root_.Filter.sets : Filter α → Set (Set α)) := by
  intro f g h
  ext s
  rw [← _root_.Filter.mem_sets, ← _root_.Filter.mem_sets, h]

/-! ## U013 · `Filter.copy_eq` (source line 118) -/

lemma copy_eq {S : Set (Set α)} (hmem : ∀ s : Set α, s ∈ S ↔ s ∈ f) :
    f.copy S hmem = f :=
  _root_.Filter.ext hmem

/-! ## U014 · `Filter.biInter_mem'` (source line 120) -/

theorem biInter_mem' {β : Type v} {s : β → Set α} {is : Set β} (hf : is.Subsingleton) :
    (⋂ i ∈ is, s i) ∈ f ↔ ∀ i ∈ is, s i ∈ f := by
  apply Subsingleton.induction_on hf <;> simp

/-! ## U015 · `Filter.iInter_mem'` (source line 125) -/

theorem iInter_mem' {β : Sort v} {s : β → Set α} [Subsingleton β] :
    (⋂ i, s i) ∈ f ↔ ∀ i, s i ∈ f := by
  rw [← sInter_range, sInter_eq_biInter, _root_.Filter.biInter_mem' (subsingleton_range s),
    forall_mem_range]

/-! ## U016 · `Filter.exists_mem_subset_iff` (source line 130) -/

theorem exists_mem_subset_iff : (∃ t ∈ f, t ⊆ s) ↔ s ∈ f :=
  ⟨fun ⟨_, ht, ts⟩ => _root_.Filter.mem_of_superset ht ts, fun hs => ⟨s, hs, Subset.rfl⟩⟩

/-! ## U017 · `Filter.monotone_mem` (source line 133) -/

theorem monotone_mem {f : Filter α} : Monotone fun s => s ∈ f := fun _ _ hst h =>
  _root_.Filter.mem_of_superset h hst

/-! ## U018 · `Filter.exists_mem_and_iff` (source line 136) -/

theorem exists_mem_and_iff {P Q : Set α → Prop} (hP : Antitone P) (hQ : Antitone Q) :
    ((∃ u ∈ f, P u) ∧ ∃ u ∈ f, Q u) ↔ ∃ u ∈ f, P u ∧ Q u := by
  constructor
  · rintro ⟨⟨u, huf, hPu⟩, v, hvf, hQv⟩
    exact ⟨u ∩ v, _root_.Filter.inter_mem huf hvf, hP inter_subset_left hPu,
      hQ inter_subset_right hQv⟩
  · rintro ⟨u, huf, hPu, hQu⟩
    exact ⟨⟨u, huf, hPu⟩, u, huf, hQu⟩

/-! ## U019 · `Filter.mem_principal_self` (source line 152) -/

theorem mem_principal_self (s : Set α) : s ∈ _root_.Filter.principal s := Subset.rfl

/-! ## U020 · `Filter.eventually_mem_principal` (source line 154) -/

theorem eventually_mem_principal (s : Set α) :
    ∀ᶠ x in _root_.Filter.principal s, x ∈ s := _root_.Filter.mem_principal_self s

/-! ## U021 · `Filter.not_le` (source line 160) -/

protected theorem not_le : ¬f ≤ g ↔ ∃ s ∈ g, s ∉ f := by
  simp_rw [_root_.Filter.le_def, not_forall, exists_prop]

/-! ## U022 · `Filter.GenerateSets` (source line 162) -/

inductive GenerateSets (g : Set (Set α)) : Set α → Prop
  | basic {s : Set α} : s ∈ g → GenerateSets g s
  | univ : GenerateSets g univ
  | superset {s t : Set α} : GenerateSets g s → s ⊆ t → GenerateSets g t
  | inter {s t : Set α} : GenerateSets g s → GenerateSets g t → GenerateSets g (s ∩ t)

/-! ## U023 · `Filter.generate` (source line 169) -/

def generate (g : Set (Set α)) : Filter α where
  sets := {s | GenerateSets g s}
  univ_sets := GenerateSets.univ
  sets_of_superset := GenerateSets.superset
  inter_sets := GenerateSets.inter

/-! ## U024 · `Filter.mem_generate_of_mem` (source line 176) -/

lemma mem_generate_of_mem {s : Set (Set α)} {U : Set α} (h : U ∈ s) :
    U ∈ _root_.Filter.generate s :=
  _root_.Filter.GenerateSets.basic h

/-! ## U025 · `Filter.le_generate_iff` (source line 179) -/

theorem le_generate_iff {s : Set (Set α)} {f : Filter α} :
    f ≤ _root_.Filter.generate s ↔ s ⊆ f.sets :=
  Iff.intro (fun h _ hu => h <| _root_.Filter.GenerateSets.basic hu) fun h _ hu =>
    hu.recOn (fun h' => h h') _root_.Filter.univ_mem (fun _ hxy ↦ by gcongr) fun _ _ hx hy =>
      _root_.Filter.inter_mem hx hy

/-! ## U026 · `Filter.generate_singleton` (source line 184) -/

lemma generate_singleton (s : Set α) :
    _root_.Filter.generate {s} = _root_.Filter.principal s :=
  le_antisymm (fun _t ht => _root_.Filter.mem_of_superset
      (_root_.Filter.mem_generate_of_mem <| mem_singleton _) ht) <|
    _root_.Filter.le_generate_iff.2 <| singleton_subset_iff.2 Subset.rfl

/-! ## U027 · `Filter.mkOfClosure` (source line 188) -/

protected def mkOfClosure (s : Set (Set α)) (hs : (_root_.Filter.generate s).sets = s) :
    Filter α where
  sets := s
  univ_sets := hs ▸ _root_.Filter.univ_mem
  sets_of_superset := hs ▸ _root_.Filter.mem_of_superset
  inter_sets := hs ▸ _root_.Filter.inter_mem

/-! ## U028 · `Filter.mkOfClosure_sets` (source line 196) -/

theorem mkOfClosure_sets {s : Set (Set α)} {hs : (_root_.Filter.generate s).sets = s} :
    _root_.Filter.mkOfClosure s hs = _root_.Filter.generate s :=
  _root_.Filter.ext fun u =>
    show u ∈ (_root_.Filter.mkOfClosure s hs).sets ↔ u ∈ (_root_.Filter.generate s).sets from
      hs.symm ▸ Iff.rfl

/-! ## U029 · `Filter.giGenerate` (source line 201) -/

def giGenerate (α : Type u_2) :
    @GaloisInsertion (Set (Set α)) (Filter α)ᵒᵈ _ _ _root_.Filter.generate _root_.Filter.sets where
  gc _ _ := _root_.Filter.le_generate_iff
  le_l_u _ _ h := _root_.Filter.GenerateSets.basic h
  choice s hs :=
    _root_.Filter.mkOfClosure s (le_antisymm hs <| _root_.Filter.le_generate_iff.1 le_rfl)
  choice_eq _ _ := _root_.Filter.mkOfClosure_sets

/-! ## U030 · `Filter.mem_inf_iff` (source line 209) -/

theorem mem_inf_iff {f g : Filter α} {s : Set α} :
    s ∈ f ⊓ g ↔ ∃ t₁ ∈ f, ∃ t₂ ∈ g, s = t₁ ∩ t₂ :=
  Iff.rfl

/-! ## U031 · `Filter.mem_inf_of_left` (source line 212) -/

theorem mem_inf_of_left {f g : Filter α} {s : Set α} (h : s ∈ f) : s ∈ f ⊓ g :=
  ⟨s, h, univ, _root_.Filter.univ_mem, (inter_univ s).symm⟩

/-! ## U032 · `Filter.mem_inf_of_right` (source line 215) -/

theorem mem_inf_of_right {f g : Filter α} {s : Set α} (h : s ∈ g) : s ∈ f ⊓ g :=
  ⟨univ, _root_.Filter.univ_mem, s, h, (univ_inter s).symm⟩

/-! ## U033 · `Filter.inter_mem_inf` (source line 218) -/

theorem inter_mem_inf {α : Type u} {f g : Filter α} {s t : Set α} (hs : s ∈ f) (ht : t ∈ g) :
    s ∩ t ∈ f ⊓ g :=
  ⟨s, hs, t, ht, rfl⟩

/-! ## U034 · `Filter.mem_inf_of_inter` (source line 222) -/

theorem mem_inf_of_inter {f g : Filter α} {s t u : Set α} (hs : s ∈ f) (ht : t ∈ g)
    (h : s ∩ t ⊆ u) : u ∈ f ⊓ g :=
  _root_.Filter.mem_of_superset (_root_.Filter.inter_mem_inf hs ht) h

/-! ## U035 · `Filter.mem_inf_iff_superset` (source line 226) -/

theorem mem_inf_iff_superset {f g : Filter α} {s : Set α} :
    s ∈ f ⊓ g ↔ ∃ t₁ ∈ f, ∃ t₂ ∈ g, t₁ ∩ t₂ ⊆ s :=
  ⟨fun ⟨t₁, h₁, t₂, h₂, Eq⟩ => ⟨t₁, h₁, t₂, h₂, Eq ▸ Subset.rfl⟩,
    fun ⟨_, h₁, _, h₂, sub⟩ => _root_.Filter.mem_inf_of_inter h₁ h₂ sub⟩

/-! ## U036 · `Filter.mem_sdiff_iff_union` (source line 231) -/

theorem mem_sdiff_iff_union {f g : Filter α} {s : Set α} :
    s ∈ f \ g ↔ ∀ t ∈ g, s ∪ t ∈ f :=
  ⟨fun hs _ ht => hs (_root_.Filter.mem_of_superset ht subset_union_right) subset_union_left,
    fun h t htg hst => union_eq_right.2 hst ▸ h t htg⟩

/-! ## U037 · `Filter.isLUB_sSup` (source line 238) -/

protected lemma isLUB_sSup (s : Set (Filter α)) : IsLUB s (sSup s) :=
  ⟨fun _ h₁ _ h₂ ↦ h₂ h₁, fun _ h₁ _ h₂ _ h₃ ↦ h₁ h₃ h₂⟩

/-! ## U038 · `Filter.isGLB_sInf` (source line 241) -/

protected lemma isGLB_sInf (s : Set (Filter α)) : IsGLB s (sInf s) :=
  isLUB_lowerBounds.mp (_root_.Filter.sSup_lowerBounds _ ▸ _root_.Filter.isLUB_sSup _)

/-! ## U039 · `Filter.instCompleteLatticeFilter` (source line 244, anonymous instance) -/

instance instCompleteLatticeFilter : CompleteLattice (Filter α) where
  inf a b := min a b
  sup a b := max a b
  le_sup_left _ _ _ h := h.1
  le_sup_right _ _ _ h := h.2
  sup_le _ _ _ h₁ h₂ _ h := ⟨h₁ h, h₂ h⟩
  inf_le_left _ _ _ := _root_.Filter.mem_inf_of_left
  inf_le_right _ _ _ := _root_.Filter.mem_inf_of_right
  le_inf := fun _ _ _ h₁ h₂ _s ⟨_a, ha, _b, hb, hs⟩ =>
    hs.symm ▸ _root_.Filter.inter_mem (h₁ ha) (h₂ hb)
  isLUB_sSup := _root_.Filter.isLUB_sSup
  isGLB_sInf := _root_.Filter.isGLB_sInf
  le_top _ _ := _root_.Filter.univ_mem'
  bot_le _ _ _ := trivial

/-! ## U040 · `Filter.instInhabited` (source line 259, anonymous instance) -/

instance instInhabited : Inhabited (Filter α) := ⟨⊥⟩

/-! ## U041 · `Filter.NeBot.ne` (source line 263) -/

theorem NeBot.ne {f : Filter α} (hf : _root_.Filter.NeBot f) : f ≠ ⊥ := hf.ne'

/-! ## U042 · `Filter.not_neBot` (source line 265) -/

theorem not_neBot {f : Filter α} : ¬_root_.Filter.NeBot f ↔ f = ⊥ :=
  _root_.Filter.neBot_iff.not_left

/-! ## U043 · `Filter.NeBot.mono` (source line 268) -/

theorem NeBot.mono {f g : Filter α} (hf : _root_.Filter.NeBot f) (hg : f ≤ g) :
    _root_.Filter.NeBot g :=
  ⟨ne_bot_of_le_ne_bot hf.1 hg⟩

/-! ## U044 · `Filter.neBot_of_le` (source line 272) -/

theorem neBot_of_le {f g : Filter α} [hf : _root_.Filter.NeBot f] (hg : f ≤ g) :
    _root_.Filter.NeBot g := hf.mono hg

/-! ## U045 · `Filter.sup_neBot` (source line 275) -/

theorem sup_neBot {f g : Filter α} :
    _root_.Filter.NeBot (f ⊔ g) ↔ _root_.Filter.NeBot f ∨ _root_.Filter.NeBot g := by
  simp only [_root_.Filter.neBot_iff, not_and_or, Ne, sup_eq_bot_iff]

/-! ## U046 · `Filter.neBot_sup_of_left` (source line 278, instance in source) -/

theorem neBot_sup_of_left {f g : Filter α} [hf : _root_.Filter.NeBot f] :
    _root_.Filter.NeBot (f ⊔ g) :=
  _root_.Filter.sup_neBot.2 (Or.inl hf)

/-! ## U047 · `Filter.neBot_sup_of_right` (source line 279, instance in source) -/

theorem neBot_sup_of_right {f g : Filter α} [hg : _root_.Filter.NeBot g] :
    _root_.Filter.NeBot (f ⊔ g) :=
  _root_.Filter.sup_neBot.2 (Or.inr hg)

/-! ## U048 · `Filter.not_disjoint_self_iff` (source line 281) -/

theorem not_disjoint_self_iff {f : Filter α} :
    ¬Disjoint f f ↔ _root_.Filter.NeBot f := by
  rw [disjoint_self, _root_.Filter.neBot_iff]

/-! ## U049 · `Filter.bot_sets_eq` (source line 283) -/

theorem bot_sets_eq : (⊥ : Filter α).sets = univ := rfl

/-! ## U050 · `Filter.eq_or_neBot` (source line 285) -/

theorem eq_or_neBot (f : Filter α) : f = ⊥ ∨ _root_.Filter.NeBot f :=
  (eq_or_ne f ⊥).imp_right _root_.Filter.NeBot.mk

/-! ## U051 · `Filter.sup_sets_eq` (source line 289) -/

theorem sup_sets_eq {f g : Filter α} : (f ⊔ g).sets = f.sets ∩ g.sets :=
  (_root_.Filter.giGenerate α).gc.u_inf

/-! ## U052 · `Filter.sSup_sets_eq` (source line 292) -/

theorem sSup_sets_eq {s : Set (Filter α)} :
    (sSup s).sets = ⋂ f ∈ s, (f : Filter α).sets :=
  (_root_.Filter.giGenerate α).gc.u_sInf

/-! ## U053 · `Filter.iSup_sets_eq` (source line 295) -/

theorem iSup_sets_eq {ι : Sort x} {f : ι → Filter α} :
    (iSup f).sets = ⋂ i, (f i).sets :=
  (_root_.Filter.giGenerate α).gc.u_iInf

/-! ## U054 · `Filter.generate_empty` (source line 298) -/

theorem generate_empty : _root_.Filter.generate ∅ = (⊤ : Filter α) :=
  (_root_.Filter.giGenerate α).gc.l_bot

/-! ## U055 · `Filter.generate_univ` (source line 301) -/

theorem generate_univ : _root_.Filter.generate univ = (⊥ : Filter α) :=
  bot_unique fun _ _ => _root_.Filter.GenerateSets.basic (mem_univ _)

/-! ## U056 · `Filter.generate_union` (source line 304) -/

theorem generate_union {s t : Set (Set α)} :
    _root_.Filter.generate (s ∪ t) = _root_.Filter.generate s ⊓ _root_.Filter.generate t :=
  (_root_.Filter.giGenerate α).gc.l_sup

/-! ## U057 · `Filter.generate_iUnion` (source line 308) -/

theorem generate_iUnion {ι : Sort x} {s : ι → Set (Set α)} :
    _root_.Filter.generate (⋃ i, s i) = ⨅ i, _root_.Filter.generate (s i) :=
  (_root_.Filter.giGenerate α).gc.l_iSup

/-! ## U058 · `Filter.mem_sup` (source line 312) -/

theorem mem_sup {f g : Filter α} {s : Set α} : s ∈ f ⊔ g ↔ s ∈ f ∧ s ∈ g :=
  Iff.rfl

end Filter

end BetaFilterBasic
