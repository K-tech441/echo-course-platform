import Mathlib.Order.Filter.Basic

/-!
# BetaFilterBasic · Part 2 (U059–U116)

Local restatements of the source declarations of `Mathlib.Order.Filter.Basic`
(source lines 316–597), with the same formal types and readable local proof
scripts.  Every declaration lives in the namespace `BetaFilterBasic.Filter`
(or `BetaFilterBasic.Set.Nonempty` for U116) and keeps the source binder
structure.

The source proofs are followed closely; where the source proof relies on the
generic `disjoint_iff` for lattice elements, the fully qualified root name is
written explicitly (`_root_.disjoint_iff`) to avoid picking up the filter
version `Filter.disjoint_iff`.
-/

open Function Set Order
open Filter
open scoped symmDiff

universe u v w x y

namespace BetaFilterBasic

namespace Filter

variable {α : Type u} {β : Type v} {γ : Type w} {δ : Type*} {ι : Sort x}
variable {f g : Filter α} {s t : Set α}

/-! ### U059 · `Filter.union_mem_sup` (source line 316) -/

theorem union_mem_sup {f g : Filter α} {s t : Set α} (hs : s ∈ f) (ht : t ∈ g) :
    s ∪ t ∈ f ⊔ g :=
  ⟨mem_of_superset hs subset_union_left, mem_of_superset ht subset_union_right⟩

/-! ### U060 · `Filter.mem_iSup` (source line 319) -/

theorem mem_iSup {ι : Sort x} {x : Set α} {f : ι → Filter α} :
    x ∈ iSup f ↔ ∀ i, x ∈ f i := by
  simp only [← Filter.mem_sets, iSup_sets_eq, mem_iInter]

/-! ### U061 · `Filter.iSup_neBot` (source line 323) -/

theorem iSup_neBot {ι : Sort x} {f : ι → Filter α} :
    (⨆ i, f i).NeBot ↔ ∃ i, (f i).NeBot := by
  simp [neBot_iff]

/-! ### U062 · `Filter.iInf_eq_generate` (source line 327) -/

theorem iInf_eq_generate {ι : Sort x} (s : ι → Filter α) :
    iInf s = Filter.generate (⋃ i, (s i).sets) :=
  eq_of_forall_le_iff fun _ ↦ by simp [le_generate_iff]

/-! ### U063 · `Filter.mem_iInf_of_mem` (source line 330) -/

theorem mem_iInf_of_mem {ι : Sort x} {f : ι → Filter α} (i : ι) {s : Set α}
    (hs : s ∈ f i) : s ∈ ⨅ i, f i :=
  iInf_le f i hs

/-! ### U064 · `Filter.iInf_sets_induct` (source line 333) -/

theorem iInf_sets_induct {ι : Sort x} {f : ι → Filter α} {s : Set α} (hs : s ∈ iInf f)
    {p : Set α → Prop} (uni : p univ)
    (ins : ∀ {i s₁ s₂}, s₁ ∈ f i → p s₂ → p (s₁ ∩ s₂)) : p s := by
  have p_of_f : ∀ i, ∀ s ∈ f i, p s := fun i s hs ↦ by simpa using ins hs uni
  let q : Set α → Prop := fun t ↦ t ∈ iInf f ∧ ∀ t', t ⊆ t' → p t'
  have q_mono : Monotone q := fun a b hab ha ↦
    ⟨mem_of_superset ha.1 hab, fun t hbt ↦ ha.2 _ (hab.trans hbt)⟩
  have A : ∀ i, ∀ s ∈ f i, ∀ t, q t → q (s ∩ t) := fun i s hs t ht ↦ by
    use inter_mem (mem_iInf_of_mem _ hs) ht.1
    intro u hu
    have : u = (u ∪ s) ∩ (u ∪ t) := by
      rwa [← union_eq_left, union_inter_distrib_left, eq_comm] at hu
    rw [this]
    exact ins (mem_of_superset hs subset_union_right) (ht.2 _ subset_union_right)
  have B : ∀ s t, q s → q t → q (s ∩ t) := fun s t hqs hqt ↦ by
    let 𝓕 : Filter α :=
    { sets := {s | ∀ t, q t → q (s ∩ t)}
      univ_sets := by simp
      sets_of_superset ha hab t ht := q_mono (inter_subset_inter_left _ hab) (ha t ht)
      inter_sets ha hb t ht := by simpa [inter_assoc] using ha _ (hb _ ht) }
    exact (le_iInf_iff.mpr A : 𝓕 ≤ iInf f) hqs.1 _ hqt
  have C : ∀ i, ∀ s ∈ f i, q s := fun i s hs ↦
    ⟨mem_iInf_of_mem _ hs, fun t hst ↦ p_of_f _ _ (mem_of_superset hs hst)⟩
  let 𝓖 : Filter α :=
  { sets := {t | q t}
    univ_sets := by simpa [q] using uni
    sets_of_superset ha hab :=
      ⟨mem_of_superset ha.1 hab, fun t hbt ↦ ha.2 _ (hab.trans hbt)⟩
    inter_sets := B _ _ }
  have : 𝓖 ≤ iInf f := le_iInf_iff.mpr C
  exact (this hs).2 s subset_rfl

/-! ### U065 · `Filter.le_principal_iff` (source line 365) -/

theorem le_principal_iff {s : Set α} {f : Filter α} :
    f ≤ Filter.principal s ↔ s ∈ f :=
  ⟨fun h => h Subset.rfl, fun hs _ ht => mem_of_superset hs ht⟩

/-! ### U066 · `Filter.Iic_principal` (source line 369) -/

theorem Iic_principal (s : Set α) : Set.Iic (Filter.principal s) = {l | s ∈ l} :=
  Set.ext fun _ => le_principal_iff

/-! ### U067 · `Filter.principal_mono` (source line 372) -/

theorem principal_mono {s t : Set α} : Filter.principal s ≤ Filter.principal t ↔ s ⊆ t := by
  simp only [le_principal_iff, mem_principal]

/-! ### U068 · `Filter.monotone_principal` (source line 376) -/

theorem monotone_principal : Monotone (Filter.principal : Set α → Filter α) :=
  fun _ _ => principal_mono.2

/-! ### U069 · `Filter.principal_eq_iff_eq` (source line 379) -/

theorem principal_eq_iff_eq {s t : Set α} :
    Filter.principal s = Filter.principal t ↔ s = t := by
  simp only [le_antisymm_iff, le_principal_iff, mem_principal]

/-! ### U070 · `Filter.principal_injective` (source line 382) -/

theorem principal_injective : Injective (Filter.principal : Set α → Filter α) :=
  fun _ _ => principal_eq_iff_eq.mp

/-! ### U071 · `Filter.join_principal_eq_sSup` (source line 385) -/

theorem join_principal_eq_sSup {s : Set (Filter α)} :
    Filter.join (Filter.principal s) = sSup s := rfl

/-! ### U072 · `Filter.principal_univ` (source line 387) -/

theorem principal_univ : Filter.principal (univ : Set α) = ⊤ :=
  top_unique <| by simp only [le_principal_iff, mem_top]

/-! ### U073 · `Filter.principal_empty` (source line 390) -/

theorem principal_empty : Filter.principal (∅ : Set α) = ⊥ :=
  bot_unique fun _ _ => empty_subset _

/-! ### U074 · `Filter.generate_eq_biInf` (source line 394) -/

theorem generate_eq_biInf (S : Set (Set α)) :
    Filter.generate S = ⨅ s ∈ S, Filter.principal s :=
  eq_of_forall_le_iff fun f => by simp [le_generate_iff, subset_def]

/-! ### U075 · `Filter.empty_mem_iff_bot` (source line 399) -/

theorem empty_mem_iff_bot {f : Filter α} : ∅ ∈ f ↔ f = ⊥ :=
  ⟨fun h => bot_unique fun s _ => mem_of_superset h (empty_subset s),
    fun h => h.symm ▸ mem_bot⟩

/-! ### U076 · `Filter.nonempty_of_mem` (source line 402) -/

theorem nonempty_of_mem {f : Filter α} [hf : NeBot f] {s : Set α} (hs : s ∈ f) :
    s.Nonempty :=
  s.eq_empty_or_nonempty.elim
    (fun h => absurd hs (h.symm ▸ mt empty_mem_iff_bot.mp hf.1)) id

/-! ### U077 · `Filter.NeBot.nonempty_of_mem` (source line 405) -/

theorem NeBot.nonempty_of_mem {f : Filter α} (hf : NeBot f) {s : Set α} (hs : s ∈ f) :
    s.Nonempty :=
  @Filter.nonempty_of_mem α f hf s hs

/-! ### U078 · `Filter.empty_notMem` (source line 408) -/

theorem empty_notMem (f : Filter α) [NeBot f] : ∅ ∉ f := fun h =>
  (nonempty_of_mem h).ne_empty rfl

/-! ### U079 · `Filter.nonempty_of_neBot` (source line 411) -/

theorem nonempty_of_neBot (f : Filter α) [NeBot f] : Nonempty α :=
  Exists.nonempty <| nonempty_of_mem (univ_mem : univ ∈ f)

/-! ### U080 · `Filter.compl_notMem` (source line 414) -/

theorem compl_notMem {f : Filter α} {s : Set α} [NeBot f] (h : s ∈ f) : sᶜ ∉ f :=
  fun hsc => (nonempty_of_mem (inter_mem h hsc)).ne_empty <| inter_compl_self s

/-! ### U081 · `Filter.filter_eq_bot_of_isEmpty` (source line 417) -/

theorem filter_eq_bot_of_isEmpty [IsEmpty α] (f : Filter α) : f = ⊥ :=
  empty_mem_iff_bot.mp <| univ_mem' isEmptyElim

/-! ### U082 · `Filter.disjoint_iff` (source line 420) -/

protected lemma disjoint_iff {f g : Filter α} :
    Disjoint f g ↔ ∃ s ∈ f, ∃ t ∈ g, Disjoint s t := by
  simp only [_root_.disjoint_iff, ← empty_mem_iff_bot, mem_inf_iff, inf_eq_inter, bot_eq_empty,
    @eq_comm _ ∅]

/-! ### U083 · `Filter.disjoint_of_disjoint_of_mem` (source line 424) -/

theorem disjoint_of_disjoint_of_mem {f g : Filter α} {s t : Set α} (h : Disjoint s t)
    (hs : s ∈ f) (ht : t ∈ g) : Disjoint f g :=
  Filter.disjoint_iff.mpr ⟨s, hs, t, ht, h⟩

/-! ### U084 · `Filter.NeBot.not_disjoint` (source line 428) -/

theorem NeBot.not_disjoint {f : Filter α} {s t : Set α} (hf : NeBot f) (hs : s ∈ f)
    (ht : t ∈ f) : ¬Disjoint s t := fun h =>
  not_disjoint_self_iff.2 hf <| Filter.disjoint_iff.2 ⟨s, hs, t, ht, h⟩

/-! ### U085 · `Filter.inf_eq_bot_iff` (source line 431) -/

theorem inf_eq_bot_iff {f g : Filter α} :
    f ⊓ g = ⊥ ↔ ∃ U ∈ f, ∃ V ∈ g, U ∩ V = ∅ := by
  constructor
  · intro h
    have hd : Disjoint f g := (_root_.disjoint_iff).mpr h
    obtain ⟨U, hU, V, hV, hUV⟩ := (_root_.Filter.disjoint_iff).mp hd
    exact ⟨U, hU, V, hV, Set.disjoint_iff_inter_eq_empty.mp hUV⟩
  · rintro ⟨U, hU, V, hV, hUV⟩
    have hd : Disjoint f g := (_root_.Filter.disjoint_iff).mpr
      ⟨U, hU, V, hV, Set.disjoint_iff_inter_eq_empty.mpr hUV⟩
    exact (_root_.disjoint_iff).mp hd

/-! ### U086 · `Filter.unique` (source line 434) -/

instance unique [IsEmpty α] : Unique (Filter α) where
  default := ⊥
  uniq := filter_eq_bot_of_isEmpty

/-! ### U087 · `Filter.NeBot.nonempty` (source line 439) -/

theorem NeBot.nonempty (f : Filter α) [hf : NeBot f] : Nonempty α :=
  not_isEmpty_iff.mp fun _ => hf.ne (Subsingleton.elim _ _)

/-! ### U088 · `Filter.eq_top_of_neBot` (source line 442) -/

theorem eq_top_of_neBot [Subsingleton α] (l : Filter α) [NeBot l] : l = ⊤ := by
  refine top_unique fun s hs => ?_
  obtain rfl : s = univ := Subsingleton.eq_univ_of_nonempty (nonempty_of_mem hs)
  exact univ_mem

/-! ### U089 · `Filter.forall_mem_nonempty_iff_neBot` (source line 449) -/

theorem forall_mem_nonempty_iff_neBot {f : Filter α} :
    (∀ s : Set α, s ∈ f → s.Nonempty) ↔ NeBot f :=
  ⟨fun h => ⟨fun hf => not_nonempty_empty (h ∅ <| hf.symm ▸ mem_bot)⟩, @nonempty_of_mem _ _⟩

/-! ### U090 · `Filter.instNeBotTop` (source line 453) -/

instance instNeBotTop [Nonempty α] : NeBot (⊤ : Filter α) :=
  forall_mem_nonempty_iff_neBot.1 fun s hs => by rwa [mem_top.1 hs, ← nonempty_iff_univ_nonempty]

/-! ### U091 · `Filter.instNontrivialFilter` (source line 456) -/

instance instNontrivialFilter [Nonempty α] : Nontrivial (Filter α) :=
  ⟨⟨⊤, ⊥, instNeBotTop.ne⟩⟩

/-! ### U092 · `Filter.nontrivial_iff_nonempty` (source line 459) -/

theorem nontrivial_iff_nonempty : Nontrivial (Filter α) ↔ Nonempty α :=
  ⟨fun _ =>
    by_contra fun h' =>
      haveI := not_nonempty_iff.1 h'
      not_subsingleton (Filter α) inferInstance,
    @Filter.instNontrivialFilter α⟩

/-! ### U093 · `Filter.eq_sInf_of_mem_iff_exists_mem` (source line 466) -/

theorem eq_sInf_of_mem_iff_exists_mem {S : Set (Filter α)} {l : Filter α}
    (h : ∀ {s}, s ∈ l ↔ ∃ f ∈ S, s ∈ f) : l = sInf S :=
  le_antisymm (le_sInf fun f hf _ hs => h.2 ⟨f, hf, hs⟩)
    fun _ hs => let ⟨_, hf, hs⟩ := h.1 hs; (sInf_le hf) hs

/-! ### U094 · `Filter.eq_iInf_of_mem_iff_exists_mem` (source line 471) -/

theorem eq_iInf_of_mem_iff_exists_mem {ι : Sort x} {f : ι → Filter α} {l : Filter α}
    (h : ∀ {s}, s ∈ l ↔ ∃ i, s ∈ f i) : l = iInf f :=
  eq_sInf_of_mem_iff_exists_mem <| h.trans (exists_range_iff (p := (_ ∈ ·))).symm

/-! ### U095 · `Filter.eq_biInf_of_mem_iff_exists_mem` (source line 475) -/

theorem eq_biInf_of_mem_iff_exists_mem {ι : Sort x} {f : ι → Filter α} {p : ι → Prop}
    {l : Filter α} (h : ∀ {s}, s ∈ l ↔ ∃ i, p i ∧ s ∈ f i) :
    l = ⨅ (i) (_ : p i), f i := by
  rw [iInf_subtype']
  exact eq_iInf_of_mem_iff_exists_mem fun {_} => by simp only [Subtype.exists, h, exists_prop]

/-! ### U096 · `Filter.iInf_sets_eq` (source line 480) -/

theorem iInf_sets_eq {ι : Sort x} {f : ι → Filter α} (h : Directed (· ≥ ·) f)
    [ne : Nonempty ι] : (iInf f).sets = ⋃ i, (f i).sets :=
  let ⟨i⟩ := ne
  let u :=
    { sets := ⋃ i, (f i).sets
      univ_sets := mem_iUnion.2 ⟨i, univ_mem⟩
      sets_of_superset := by
        simp only [mem_iUnion, exists_imp]
        exact fun i hx hxy => ⟨i, mem_of_superset hx hxy⟩
      inter_sets := by
        simp only [mem_iUnion, exists_imp]
        intro x y a hx b hy
        rcases h a b with ⟨c, ha, hb⟩
        exact ⟨c, inter_mem (ha hx) (hb hy)⟩ }
  have : u = iInf f := eq_iInf_of_mem_iff_exists_mem mem_iUnion
  congr_arg Filter.sets this.symm

/-! ### U097 · `Filter.mem_iInf_of_directed` (source line 497) -/

theorem mem_iInf_of_directed {ι : Sort x} {f : ι → Filter α} (h : Directed (· ≥ ·) f)
    [Nonempty ι] (s : Set α) : s ∈ iInf f ↔ ∃ i, s ∈ f i := by
  simp only [← Filter.mem_sets, iInf_sets_eq h, mem_iUnion]

/-! ### U098 · `Filter.mem_biInf_of_directed` (source line 501) -/

theorem mem_biInf_of_directed {β : Type v} {f : β → Filter α} {s : Set β}
    (h : DirectedOn (f ⁻¹'o (· ≥ ·)) s) (ne : s.Nonempty) {t : Set α} :
    (t ∈ ⨅ i ∈ s, f i) ↔ ∃ i ∈ s, t ∈ f i := by
  have := ne.to_subtype
  simp_rw [iInf_subtype', mem_iInf_of_directed h.directed_val, Subtype.exists, exists_prop]

/-! ### U099 · `Filter.biInf_sets_eq` (source line 506) -/

theorem biInf_sets_eq {β : Type v} {f : β → Filter α} {s : Set β}
    (h : DirectedOn (f ⁻¹'o (· ≥ ·)) s) (ne : s.Nonempty) :
    (⨅ i ∈ s, f i).sets = ⋃ i ∈ s, (f i).sets :=
  ext fun t => by simp [mem_biInf_of_directed h ne]

/-! ### U100 · `Filter.sup_join` (source line 510) -/

theorem sup_join {f₁ f₂ : Filter (Filter α)} :
    Filter.join f₁ ⊔ Filter.join f₂ = Filter.join (f₁ ⊔ f₂) :=
  Filter.ext fun x => by simp only [mem_sup, mem_join]

/-! ### U101 · `Filter.iSup_join` (source line 514) -/

theorem iSup_join {ι : Sort w} {f : ι → Filter (Filter α)} :
    ⨆ x, Filter.join (f x) = Filter.join (⨆ x, f x) :=
  Filter.ext fun x => by simp only [mem_iSup, mem_join]

/-! ### U102 · `Filter.instCoframe` (source line 519) -/

instance instCoframe : Coframe (Filter α) where
  sdiff_le_iff a b c :=
    ⟨fun h s hs ↦ h hs.right hs.left (subset_refl s),
      fun h s hsc t htb hst ↦ h ⟨htb, mem_of_superset hsc hst⟩⟩
  top_sdiff f := by
    ext s
    simp only [mem_sdiff_iff_union, Filter.hnot_def, mem_principal, compl_subset_iff_union,
      mem_top_iff_forall, eq_univ_iff_forall, ker, mem_union, mem_sInter, Filter.mem_sets]
    grind

/-! ### U103 · `Filter.iInf_neBot_of_directed'` (source line 530) -/

theorem iInf_neBot_of_directed' {ι : Sort x} {f : ι → Filter α} [Nonempty ι]
    (hd : Directed (· ≥ ·) f) : (∀ i, NeBot (f i)) → NeBot (iInf f) :=
  not_imp_not.1 <| by simpa only [not_forall, not_neBot, ← empty_mem_iff_bot,
    mem_iInf_of_directed hd] using id

/-! ### U104 · `Filter.iInf_neBot_of_directed` (source line 537) -/

theorem iInf_neBot_of_directed {ι : Sort x} {f : ι → Filter α} [hn : Nonempty α]
    (hd : Directed (· ≥ ·) f) (hb : ∀ i, NeBot (f i)) : NeBot (iInf f) := by
  cases isEmpty_or_nonempty ι
  · constructor
    simp [top_ne_bot]
  · exact iInf_neBot_of_directed' hd hb

/-! ### U105 · `Filter.sInf_neBot_of_directed'` (source line 546) -/

theorem sInf_neBot_of_directed' {s : Set (Filter α)} (hne : s.Nonempty)
    (hd : DirectedOn (· ≥ ·) s) (hbot : ⊥ ∉ s) : NeBot (sInf s) :=
  (sInf_eq_iInf' s).symm ▸
    @iInf_neBot_of_directed' _ _ _ hne.to_subtype hd.directed_val fun ⟨_, hf⟩ =>
      ⟨ne_of_mem_of_not_mem hf hbot⟩

/-! ### U106 · `Filter.sInf_neBot_of_directed` (source line 552) -/

theorem sInf_neBot_of_directed [Nonempty α] {s : Set (Filter α)}
    (hd : DirectedOn (· ≥ ·) s) (hbot : ⊥ ∉ s) : NeBot (sInf s) :=
  (sInf_eq_iInf' s).symm ▸
    iInf_neBot_of_directed hd.directed_val fun ⟨_, hf⟩ => ⟨ne_of_mem_of_not_mem hf hbot⟩

/-! ### U107 · `Filter.iInf_neBot_iff_of_directed'` (source line 557) -/

theorem iInf_neBot_iff_of_directed' {ι : Sort x} {f : ι → Filter α} [Nonempty ι]
    (hd : Directed (· ≥ ·) f) : NeBot (iInf f) ↔ ∀ i, NeBot (f i) :=
  ⟨fun H i => H.mono (iInf_le _ i), iInf_neBot_of_directed' hd⟩

/-! ### U108 · `Filter.iInf_neBot_iff_of_directed` (source line 561) -/

theorem iInf_neBot_iff_of_directed {ι : Sort x} {f : ι → Filter α} [Nonempty α]
    (hd : Directed (· ≥ ·) f) : NeBot (iInf f) ↔ ∀ i, NeBot (f i) :=
  ⟨fun H i => H.mono (iInf_le _ i), iInf_neBot_of_directed hd⟩

/-! ### U109 · `Filter.inf_principal` (source line 567) -/

theorem inf_principal {s t : Set α} :
    Filter.principal s ⊓ Filter.principal t = Filter.principal (s ∩ t) :=
  le_antisymm
    (by simp only [le_principal_iff, mem_inf_iff]; exact ⟨s, Subset.rfl, t, Subset.rfl, rfl⟩)
    (by simp)

/-! ### U110 · `Filter.sup_principal` (source line 573) -/

theorem sup_principal {s t : Set α} :
    Filter.principal s ⊔ Filter.principal t = Filter.principal (s ∪ t) :=
  Filter.ext fun u => by simp only [union_subset_iff, mem_sup, mem_principal]

/-! ### U111 · `Filter.iSup_principal` (source line 577) -/

theorem iSup_principal {ι : Sort w} {s : ι → Set α} :
    ⨆ x, Filter.principal (s x) = Filter.principal (⋃ i, s i) :=
  Filter.ext fun x => by simp only [mem_iSup, mem_principal, iUnion_subset_iff]

/-! ### U112 · `Filter.principal_sdiff_principal` (source line 581) -/

theorem principal_sdiff_principal {s t : Set α} :
    Filter.principal s \ Filter.principal t = Filter.principal (s \ t) :=
  Filter.ext fun u => by
    simp only [Filter.mem_sdiff, mem_principal]
    constructor
    · intro h x hx
      have h' := h (u ∪ t) subset_union_right subset_union_left
      rcases h' hx.1 with hxu | hxt
      · exact hxu
      · exact absurd hxt hx.2
    · intro h v htv huv x hxs
      by_cases hxt : x ∈ t
      · exact htv hxt
      · exact huv (h ⟨hxs, hxt⟩)

/-! ### U113 · `Filter.hnot_principal` (source line 585) -/

theorem hnot_principal {s : Set α} : ￢Filter.principal s = Filter.principal sᶜ := by
  simp

/-! ### U114 · `Filter.principal_eq_bot_iff` (source line 589) -/

theorem principal_eq_bot_iff {s : Set α} : Filter.principal s = ⊥ ↔ s = ∅ :=
  empty_mem_iff_bot.symm.trans <| mem_principal.trans subset_empty_iff

/-! ### U115 · `Filter.principal_neBot_iff` (source line 593) -/

theorem principal_neBot_iff {s : Set α} : NeBot (Filter.principal s) ↔ s.Nonempty :=
  neBot_iff.trans <| (not_congr principal_eq_bot_iff).trans nonempty_iff_ne_empty.symm

end Filter

/-! ### U116 · `Set.Nonempty.principal_neBot` (source line 597) -/

namespace Set

namespace Nonempty

variable {α : Type u} {s : Set α}

theorem principal_neBot : s.Nonempty → (Filter.principal s).NeBot :=
  Filter.principal_neBot_iff.mpr

end Nonempty

end Set

end BetaFilterBasic
