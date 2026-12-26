# full statement inventory

module: `Mathlib.Order.Filter.Basic`

| ID | source name | kind | line | statement |
|---|---|---|---|---|
| U001 | `inhabitedMem` | def | 79 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子。由满足 $s \in \mathcal{F}$ 的子集 $s$ 所成的子类型是非空的：全集 $\alpha$ 属于 $\mathcal{F}$，故可以 $\alpha$ 为默认元素。 |
| U002 | `filter_eq_iff` | theorem | 82 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。则 $\mathcal{F} = \mathcal{G}$ 当且仅当它们的底层集合族相等，即 $F_{\mathcal{F}} = F_{\mathcal{G}}$。 |
| U003 | `sets_subset_sets` | theorem | 85 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。则 $F_{\mathcal{F}} \subseteq F_{\mathcal{G}}$ 当且仅当 $\mathcal{G} \le \mathcal{F}$。 |
| U004 | `sets_ssubset_sets` | theorem | 86 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。则 $F_{\mathcal{F}}$ 是 $F_{\mathcal{G}}$ 的真子集，当且仅当 $\mathcal{G} < \mathcal{F}$。 |
| U005 | `coext` | theorem | 88 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。若对每个子集 $s \subseteq \alpha$ 都有 $s^{\complement} \in \mathcal{F}$ 当且仅当 $s^{\complement} \in \mathcal{G}$，则 $\mathcal{F} = \mathcal{G}$。 |
| U006 | `instTransSetMem` | def | 93 | 设 $\alpha$ 为类型。对 $\alpha$ 的子集 $x_1, x_2$ 与 $\alpha$ 上的滤子 $\mathcal{F}$，若 $x_1 \supseteq x_2$ 且 $x_2 \in \mathcal{F}$，则 $x_1 \in \mathcal{F}$。这一关系复合构成一个传递性实例。 |
| U007 | `instTransSetMem_1` | def | 96 | 设 $\alpha$ 为类型。对 $\alpha$ 的子集 $x_1, x_2$ 与 $\alpha$ 上的滤子 $\mathcal{F}$，若 $x_1 \in \mathcal{F}$ 且 $x_1 \subseteq x_2$，则 $x_2 \in \mathcal{F}$。这一关系复合构成一个传递性实例。 |
| U008 | `inter_mem_iff` | theorem | 99 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子，$s, t \subseteq \alpha$。则 $s \cap t \in \mathcal{F}$ 当且仅当 $s \in \mathcal{F}$ 且 $t \in \mathcal{F}$。 |
| U009 | `sdiff_mem` | theorem | 104 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子，$s, t \subseteq \alpha$。若 $s \in \mathcal{F}$ 且 $t^{\complement} \in \mathcal{F}$，则 $s \setminus t \in \mathcal{F}$。 |
| U010 | `diff_mem` | theorem | 107 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子，$s, t \subseteq \alpha$。若 $s \in \mathcal{F}$ 且 $t^{\complement} \in \mathcal{F}$，则 $s \setminus t \in \mathcal{F}$。 |
| U011 | `congr_sets` | theorem | 109 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子，$s, t \subseteq \alpha$。若集合 $\{x \mid x \in s \leftrightarrow x \in t\}$ 属于 $\mathcal{F}$，则 $s \in \mathcal{F}$ 当且仅当 $t \in \mathcal{F}$。 |
| U012 | `sets_injective` | theorem | 113 | 设 $\alpha$ 为类型。把 $\alpha$ 上的滤子 $\mathcal{F}$ 送到其底层集合族 $F_{\mathcal{F}}$ 的映射是单射：若 $F_{\mathcal{F}} = F_{\mathcal{G}}$，则 $\mathcal{F} = \mathcal{G}$。 |
| U013 | `copy_eq` | theorem | 118 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子，$S$ 是 $\alpha$ 的子集族，且对每个子集 $s$ 有 $s \in S$ 当且仅当 $s \in \mathcal{F}$。则用集合族 $S$ 改写底层集合族所得的滤子 $\operatorname{copy}(\mathcal{F}, S)$ 等于 $\mathcal{F}$。 |
| U014 | `biInter_mem'` | theorem | 120 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子，$\beta$ 为类型，$s : \beta \to \mathcal{P}(\alpha)$ 为 $\beta$ 到子集的映射，$I \subseteq \beta$ 至多含一个元素（即 $I$ 是子单点集）。则 $\bigcap_{i \in I} s_i \in \mathcal{F}$ 当且仅当对每个 $i \in I$ 都有 $s_i \in \mathcal{F}$。 |
| U015 | `iInter_mem'` | theorem | 125 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子，$\beta$ 为（任意宇宙的）索引类型且至多含一个元素（子单点类型），$s : \beta \to \mathcal{P}(\alpha)$。则 $\bigcap_{i \in \beta} s_i \in \mathcal{F}$ 当且仅当对每个 $i \in \beta$ 都有 $s_i \in \mathcal{F}$。 |
| U016 | `exists_mem_subset_iff` | theorem | 130 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子，$s \subseteq \alpha$。则存在 $t \in \mathcal{F}$ 使 $t \subseteq s$，当且仅当 $s \in \mathcal{F}$。 |
| U017 | `monotone_mem` | theorem | 133 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子。则函数 $s \mapsto (s \in \mathcal{F})$ 关于集合包含序与命题序是单调的：若 $s \subseteq t$ 且 $s \in \mathcal{F}$，则 $t \in \mathcal{F}$。 |
| U018 | `exists_mem_and_iff` | theorem | 136 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子，$P, Q$ 是 $\alpha$ 子集上的性质，且 $P$ 与 $Q$ 都关于包含反向单调（子集越小越容易满足）。则“存在 $u \in \mathcal{F}$ 满足 $P(u)$ 且存在 $u \in \mathcal{F}$ 满足 $Q(u)$”当且仅当“存在 $u \in \mathcal{F}$ 同时满足 $P(u)$ 与 $Q(u)$”。 |
| U019 | `mem_principal_self` | theorem | 152 | 设 $\alpha$ 为类型，$s \subseteq \alpha$。则 $s$ 属于以 $s$ 生成的主滤子 $\operatorname{prin}(s)$（其成员恰为 $s$ 的所有超集）。 |
| U020 | `eventually_mem_principal` | theorem | 154 | 设 $\alpha$ 为类型，$s \subseteq \alpha$。则沿主滤子 $\operatorname{prin}(s)$，最终有 $x \in s$（即 $\{x \mid x \in s\} \in \operatorname{prin}(s)$）。 |
| U021 | `not_le` | theorem | 160 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。则 $\mathcal{F} \le \mathcal{G}$ 不成立，当且仅当存在 $s \in \mathcal{G}$ 使得 $s \notin \mathcal{F}$。 |
| U022 | `GenerateSets` | inductive | 162 | 设 $\alpha$ 为类型，$g$ 是 $\alpha$ 的子集族。谓词 $\operatorname{Gen}_g(s)$（$s \subseteq \alpha$）由以下四条规则归纳生成：其一（基本）若 $s \in g$ 则 $\operatorname{Gen}_g(s)$；其二全集满足该谓词；其三（向上）若 $\operatorname{Gen}_g(s)$ 且 $s \subseteq t$，则 $\operatorname{Gen}_g(t)$；其四（交）若 $\operatorname{Gen}_g(s)$ 且 $\operatorname{Gen}_g(t)$，则 $\operatorname{Gen}_g(s \cap t)$。 |
| U023 | `generate` | def | 169 | 设 $\alpha$ 为类型，$g$ 是 $\alpha$ 的子集族。以 $g$ 的闭包 $\{s \mid \operatorname{Gen}_g(s)\}$ 为底层集合族，构成一个滤子，称为由 $g$ 生成的滤子 $\operatorname{gen}(g)$。 |
| U024 | `mem_generate_of_mem` | theorem | 176 | 设 $\alpha$ 为类型，$g$ 是 $\alpha$ 的子集族，$U \in g$。则 $U$ 属于由 $g$ 生成的滤子 $\operatorname{gen}(g)$。 |
| U025 | `le_generate_iff` | theorem | 179 | 设 $\alpha$ 为类型，$g$ 是 $\alpha$ 的子集族，$\mathcal{F}$ 是 $\alpha$ 上的滤子。则 $\mathcal{F} \le \operatorname{gen}(g)$ 当且仅当 $g$ 的每个元素都属于 $\mathcal{F}$（即 $g$ 包含于 $\mathcal{F}$ 的底层集合族）。 |
| U026 | `generate_singleton` | theorem | 184 | 设 $\alpha$ 为类型，$s \subseteq \alpha$。则由单元素族 $\{s\}$ 生成的滤子等于以 $s$ 为主元的主滤子：$\operatorname{gen}(\{s\}) = \operatorname{prin}(s)$。 |
| U027 | `mkOfClosure` | def | 188 | 设 $\alpha$ 为类型，$S$ 是 $\alpha$ 的子集族，并假设 $S$ 已经等于由 $S$ 生成的滤子的底层集合族（即 $\operatorname{gen}(S)$ 的成员集恰好是 $S$ 的元素）。则由集合族 $S$ 本身作底层集合族，可构造一个 $\alpha$ 上的滤子。 |
| U028 | `mkOfClosure_sets` | theorem | 196 | 设 $\alpha$ 为类型，$S$ 是 $\alpha$ 的子集族，并设 $S$ 等于 $\operatorname{gen}(S)$ 的底层集合族。则由 $S$ 出发按上一条方式构造的滤子等于生成滤子 $\operatorname{gen}(S)$。 |
| U029 | `giGenerate` | def | 201 | 设 $\alpha$ 为类型。把子集族 $g$ 送到生成滤子 $\operatorname{gen}(g)$ 的映射 $\operatorname{gen}$，与把滤子 $\mathcal{F}$ 送到其底层集合族 $F_{\mathcal{F}}$ 的映射，构成从$\alpha$ 的子集族（以包含为序）到 $\alpha$ 上的滤子（取对偶序，即滤子序的反向）的伽罗瓦嵌入（下伴随为 $\operatorname{gen}$，上伴随为取底层集合族）。 |
| U030 | `mem_inf_iff` | theorem | 209 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子，$s \subseteq \alpha$。则 $s$ 属于下确界 $\mathcal{F} \sqcap \mathcal{G}$ 当且仅当存在 $t_1 \in \mathcal{F}$ 与 $t_2 \in \mathcal{G}$ 使 $s = t_1 \cap t_2$。 |
| U031 | `mem_inf_of_left` | theorem | 212 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子，$s \subseteq \alpha$。若 $s \in \mathcal{F}$，则 $s \in \mathcal{F} \sqcap \mathcal{G}$。 |
| U032 | `mem_inf_of_right` | theorem | 215 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子，$s \subseteq \alpha$。若 $s \in \mathcal{G}$，则 $s \in \mathcal{F} \sqcap \mathcal{G}$。 |
| U033 | `inter_mem_inf` | theorem | 218 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子，$s, t \subseteq \alpha$。若 $s \in \mathcal{F}$ 且 $t \in \mathcal{G}$，则 $s \cap t \in \mathcal{F} \sqcap \mathcal{G}$。 |
| U034 | `mem_inf_of_inter` | theorem | 222 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子，$s, t, u \subseteq \alpha$。若 $s \in \mathcal{F}$，$t \in \mathcal{G}$，且 $s \cap t \subseteq u$，则 $u \in \mathcal{F} \sqcap \mathcal{G}$。 |
| U035 | `mem_inf_iff_superset` | theorem | 226 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子，$s \subseteq \alpha$。则 $s \in \mathcal{F} \sqcap \mathcal{G}$ 当且仅当存在 $t_1 \in \mathcal{F}$ 与 $t_2 \in \mathcal{G}$ 使 $t_1 \cap t_2 \subseteq s$。 |
| U036 | `mem_sdiff_iff_union` | theorem | 231 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子，$s \subseteq \alpha$。则 $s$ 属于滤子差 $\mathcal{F} \setminus \mathcal{G}$，当且仅当对每个 $t \in \mathcal{G}$ 都有 $s \cup t \in \mathcal{F}$。 |
| U037 | `isLUB_sSup` | theorem | 238 | 设 $\alpha$ 为类型，$S$ 是 $\alpha$ 上滤子组成的集合。则 $S$ 的最小上界是 $S$ 的上确界 $\bigvee S$（在滤子序下）。 |
| U038 | `isGLB_sInf` | theorem | 241 | 设 $\alpha$ 为类型，$S$ 是 $\alpha$ 上滤子组成的集合。则 $S$ 的最大下界是 $S$ 的下确界 $\bigwedge S$（在滤子序下）。 |
| U039 | `instCompleteLatticeFilter` | def | 244 | 设 $\alpha$ 为类型。$\alpha$ 上的全体滤子在滤子序下构成完备格：任意两个滤子的下确界由集合交生成，上确界取两个底层集合族之交；任意滤子族有上确界和下确界，分别由上两条的上、下界性质给出；底元为以全体子集为底层集合族的滤子，顶元为只以全集为底层集合族的滤子。 |
| U040 | `instInhabited` | def | 259 | 设 $\alpha$ 为类型。$\alpha$ 上的滤子类型非空：以底滤子 $\bot$（底层集合族为全体子集的那个滤子）作为默认元素。 |
| U041 | `ne` | theorem | 263 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子。若 $\mathcal{F}$ 非底（即 $\mathcal{F} \ne \bot$），则 $\mathcal{F} \ne \bot$。更准确地说，非底性是“不等于底滤子”这一条件的类型类包装，本单元取出其中的不等性。 |
| U042 | `not_neBot` | theorem | 265 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子。则“$\mathcal{F}$ 非底”不成立，当且仅当 $\mathcal{F} = \bot$。 |
| U043 | `mono` | theorem | 268 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。若 $\mathcal{F}$ 非底且 $\mathcal{F} \le \mathcal{G}$，则 $\mathcal{G}$ 非底。 |
| U044 | `neBot_of_le` | theorem | 272 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。若已知 $\mathcal{F}$ 非底，且 $\mathcal{F} \le \mathcal{G}$，则 $\mathcal{G}$ 非底。 |
| U045 | `sup_neBot` | theorem | 275 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。则并滤子 $\mathcal{F} \sqcup \mathcal{G}$ 非底，当且仅当 $\mathcal{F}$ 非底或 $\mathcal{G}$ 非底。 |
| U046 | `neBot_sup_of_left` | theorem | 278 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。若 $\mathcal{F}$ 非底，则并滤子 $\mathcal{F} \sqcup \mathcal{G}$ 非底。 |
| U047 | `neBot_sup_of_right` | theorem | 279 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。若 $\mathcal{G}$ 非底，则并滤子 $\mathcal{F} \sqcup \mathcal{G}$ 非底。 |
| U048 | `not_disjoint_self_iff` | theorem | 281 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子。则 $\mathcal{F}$ 与自身不交（即 $\mathcal{F} \sqcap \mathcal{F} = \bot$）不成立，当且仅当 $\mathcal{F}$ 非底。 |
| U049 | `bot_sets_eq` | theorem | 283 | 设 $\alpha$ 为类型。底滤子 $\bot$ 的底层集合族是 $\alpha$ 的全体子集所成集合 $\mathcal{P}(\alpha)$。 |
| U050 | `eq_or_neBot` | theorem | 285 | 设 $\mathcal{F}$ 是 $\alpha$ 上的滤子。则 $\mathcal{F} = \bot$ 或 $\mathcal{F}$ 非底。 |
| U051 | `sup_sets_eq` | theorem | 289 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。则并滤子 $\mathcal{F} \sqcup \mathcal{G}$ 的底层集合族等于 $F_{\mathcal{F}} \cap F_{\mathcal{G}}$。 |
| U052 | `sSup_sets_eq` | theorem | 292 | 设 $\alpha$ 为类型，$S$ 是 $\alpha$ 上滤子组成的集合。则上确界 $\bigvee S$ 的底层集合族等于 $\bigcap_{\mathcal{F} \in S} F_{\mathcal{F}}$。 |
| U053 | `iSup_sets_eq` | theorem | 295 | 设 $\alpha$ 为类型，$\iota$ 为（任意宇宙的）指标类型，$F : \iota \to \mathcal{P}(\alpha)$ 给出一族滤子。则上确界 $\bigvee_{i} F_i$ 的底层集合族等于 $\bigcap_i F_{F_i}$。 |
| U054 | `generate_empty` | theorem | 298 | 设 $\alpha$ 为类型。由空子集族生成的滤子等于顶滤子 $\top$（其底层集合族只含全集）。 |
| U055 | `generate_univ` | theorem | 301 | 设 $\alpha$ 为类型。由 $\alpha$ 的全体子集所成族生成的滤子等于底滤子 $\bot$（其底层集合族为全体子集）。 |
| U056 | `generate_union` | theorem | 304 | 设 $\alpha$ 为类型，$g, h$ 是 $\alpha$ 的两个子集族。则由并族 $g \cup h$ 生成的滤子等于分别生成所得两个滤子的下确界：$\operatorname{gen}(g \cup h) = \operatorname{gen}(g) \sqcap \operatorname{gen}(h)$。 |
| U057 | `generate_iUnion` | theorem | 308 | 设 $\alpha$ 为类型，$\iota$ 为索引类型，$g : \iota \to \mathcal{P}(\mathcal{P}(\alpha))$ 给出一族子集族。则由指标并族 $\bigcup_i g_i$ 生成的滤子等于各生成滤子的指标下确界：$\operatorname{gen}(\bigcup_i g_i) = \bigsqcap_i \operatorname{gen}(g_i)$。 |
| U058 | `mem_sup` | theorem | 312 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子，$s \subseteq \alpha$。则 $s \in \mathcal{F} \sqcup \mathcal{G}$ 当且仅当 $s \in \mathcal{F}$ 且 $s \in \mathcal{G}$。 |
| U059 | `union_mem_sup` | theorem | 316 | 设 $\alpha$ 为类型，$\mathcal{F},\mathcal{G}$ 为 $\alpha$ 上的滤子，$s,t$ 为 $\alpha$ 的子集。若 $s\in\mathcal{F}$ 且 $t\in\mathcal{G}$，则并集 $s\cup t$ 属于上确界滤子 $\mathcal{F}\sqcup\mathcal{G}$。 |
| U060 | `mem_iSup` | theorem | 319 | 设 $\iota$ 为指标类型，$\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上的一族滤子，$x$ 为 $\alpha$ 的子集。则 $x$ 属于上确界滤子 $\bigsqcup_{i}\mathcal{F}_i$ 当且仅当对每个 $i\in\iota$ 都有 $x\in\mathcal{F}_i$。 |
| U061 | `iSup_neBot` | theorem | 323 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上的一族滤子。则上确界滤子 $\bigsqcup_i\mathcal{F}_i$ 非零（即不等于最小滤子 $\bot$）当且仅当存在 $i\in\iota$ 使 $\mathcal{F}_i$ 非零。 |
| U062 | `iInf_eq_generate` | theorem | 327 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上的一族滤子。则下确界 $\bigsqcap_i\mathcal{F}_i$ 等于由并集族 $\bigcup_i\mathcal{F}_i$（把每个滤子视为其集合族）生成的滤子 $\bigl\langle\bigcup_i\mathcal{F}_i\bigr\rangle$。 |
| U063 | `mem_iInf_of_mem` | theorem | 330 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上的一族滤子，$i_0\in\iota$，$s$ 为 $\alpha$ 的子集。若 $s\in\mathcal{F}_{i_0}$，则 $s$ 属于下确界 $\bigsqcap_i\mathcal{F}_i$。 |
| U064 | `iInf_sets_induct` | theorem | 333 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上的一族滤子，$s$ 为 $\alpha$ 的子集且 $s\in\bigsqcap_i\mathcal{F}_i$。设 $p$ 是 $\alpha$ 的子集上的性质。若 (1) 全集满足 $p$；(2) 对每个 $i$ 与任意子集 $s_1,s_2$，只要 $s_1\in\mathcal{F}_i$ 且 $p(s_2)$，就有 $p(s_1\cap s_2)$；则 $p(s)$ 成立。 |
| U065 | `le_principal_iff` | theorem | 365 | 设 $s$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $\mathcal{F}\le\mathcal{P}(s)$ 当且仅当 $s\in\mathcal{F}$；其中 $\mathcal{P}(s)=\{t\subseteq\alpha\mid s\subseteq t\}$ 是由 $s$ 的全体上集构成的主滤子。 |
| U066 | `Iic_principal` | theorem | 369 | 设 $s$ 为 $\alpha$ 的子集。则在滤子偏序下，主滤子 $\mathcal{P}(s)$ 的下闭包（即所有满足 $l\le\mathcal{P}(s)$ 的滤子 $l$ 之集）等于 $\{l\mid s\in l\}$。 |
| U067 | `principal_mono` | theorem | 372 | 设 $s,t$ 为 $\alpha$ 的子集。则 $\mathcal{P}(s)\le\mathcal{P}(t)$ 当且仅当 $s\subseteq t$。 |
| U068 | `monotone_principal` | theorem | 376 | 映射 $s\mapsto\mathcal{P}(s)$（从 $\alpha$ 的子集按包含关系组成的偏序到 $\alpha$ 上的滤子按反包含关系组成的偏序）是单调的：若 $s\subseteq t$，则 $\mathcal{P}(s)\le\mathcal{P}(t)$。 |
| U069 | `principal_eq_iff_eq` | theorem | 379 | 设 $s,t$ 为 $\alpha$ 的子集。则主滤子相等 $\mathcal{P}(s)=\mathcal{P}(t)$ 当且仅当 $s=t$。 |
| U070 | `principal_injective` | theorem | 382 | 映射 $s\mapsto\mathcal{P}(s)$ 是单射：若两个子集 $s,t$ 的主滤子相等，则 $s=t$。 |
| U071 | `join_principal_eq_sSup` | theorem | 385 | 设 $\mathcal{S}$ 是 $\alpha$ 上滤子的集合。则主滤子 $\mathcal{P}(\mathcal{S})$（把 $\mathcal{S}$ 视为「滤子的滤子」，即滤子空间 $\mathrm{Filt}(\alpha)$ 上的主滤子）的并 $\bbigvee$ 等于 $\mathcal{S}$ 在滤子偏序下的上确界：$\bbigvee(\mathcal{P}(\mathcal{S}))=\bigsqcup\mathcal{S}$。 |
| U072 | `principal_univ` | theorem | 387 | $\mathcal{P}(\alpha)=\top$：全集 $\alpha$ 的主滤子等于滤子偏序下的最大滤子 $\top$（其集合族只含全集）。 |
| U073 | `principal_empty` | theorem | 390 | $\mathcal{P}(\emptyset)=\bot$：空集的主滤子等于滤子偏序下的最小滤子 $\bot$。 |
| U074 | `generate_eq_biInf` | theorem | 394 | 设 $S$ 是若干子集组成的集合族（即 $\alpha$ 的幂集的子集）。则由 $S$ 生成的滤子 $\langle S\rangle$ 等于下确界 $\bigsqcap_{s\in S}\mathcal{P}(s)$，其中 $\mathcal{P}(s)$ 遍历 $S$ 中各集合的主滤子。 |
| U075 | `empty_mem_iff_bot` | theorem | 399 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子。则空集属于 $\mathcal{F}$ 当且仅当 $\mathcal{F}=\bot$（最小滤子，即集合族为全体子集）。 |
| U076 | `nonempty_of_mem` | theorem | 402 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非零滤子（$\mathcal{F}\ne\bot$），$s$ 为 $\alpha$ 的子集。若 $s\in\mathcal{F}$，则 $s$ 非空。 |
| U077 | `nonempty_of_mem` | theorem | 405 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$\mathcal{F}$ 非零作为显式假设给出（而非类型类实例），$s\in\mathcal{F}$。则 $s$ 非空。 |
| U078 | `empty_notMem` | theorem | 408 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非零滤子。则空集不属于 $\mathcal{F}$。 |
| U079 | `nonempty_of_neBot` | theorem | 411 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非零滤子。则 $\alpha$ 非空（存在元素）。 |
| U080 | `compl_notMem` | theorem | 414 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非零滤子，$s$ 为 $\alpha$ 的子集。若 $s\in\mathcal{F}$，则补集 $s^c$ 不属于 $\mathcal{F}$。 |
| U081 | `filter_eq_bot_of_isEmpty` | theorem | 417 | 设 $\alpha$ 为空类型（无元素），$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $\mathcal{F}=\bot$。 |
| U082 | `disjoint_iff` | theorem | 420 | 设 $\mathcal{F},\mathcal{G}$ 为 $\alpha$ 上的滤子。则 $\mathcal{F}$ 与 $\mathcal{G}$ 无交（即 $\mathcal{F}$ 与 $\mathcal{G}$ 的下确界为 $\bot$）当且仅当存在 $s\in\mathcal{F}$ 与 $t\in\mathcal{G}$ 使 $s$ 与 $t$ 无交（即 $s\cap t=\emptyset$）。 |
| U083 | `disjoint_of_disjoint_of_mem` | theorem | 424 | 设 $\mathcal{F},\mathcal{G}$ 为 $\alpha$ 上的滤子，$s\in\mathcal{F}$，$t\in\mathcal{G}$。若 $s$ 与 $t$ 无交，则 $\mathcal{F}$ 与 $\mathcal{G}$ 无交。 |
| U084 | `not_disjoint` | theorem | 428 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非零滤子，$s,t$ 为 $\alpha$ 的子集。若 $s\in\mathcal{F}$ 且 $t\in\mathcal{F}$，则 $s$ 与 $t$ 不无交（等价地 $s\cap t\ne\emptyset$）。 |
| U085 | `inf_eq_bot_iff` | theorem | 431 | 设 $\mathcal{F},\mathcal{G}$ 为 $\alpha$ 上的滤子。则 $\mathcal{F}\sqcap\mathcal{G}=\bot$ 当且仅当存在 $U\in\mathcal{F}$ 与 $V\in\mathcal{G}$ 使 $U\cap V=\emptyset$。 |
| U086 | `unique` | def | 434 | 若 $\alpha$ 为空类型，则 $\alpha$ 上的滤子类带有唯一元素结构：以最小滤子 $\bot$ 为默认元，且每个滤子 $l$ 都等于 $\bot$。 |
| U087 | `nonempty` | theorem | 439 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非零滤子。则 $\alpha$ 非空。 |
| U088 | `eq_top_of_neBot` | theorem | 442 | 设 $\alpha$ 为子单类型（任意两元素相等），$\mathcal{F}$ 为 $\alpha$ 上的非零滤子。则 $\mathcal{F}=\top$（最大滤子，其集合族为 $\{\alpha\}$）。 |
| U089 | `forall_mem_nonempty_iff_neBot` | theorem | 449 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $\mathcal{F}$ 非零当且仅当 $\mathcal{F}$ 的每个集合都非空。 |
| U090 | `instNeBotTop` | theorem | 453 | 若 $\alpha$ 非空，则最大滤子 $\top$ 非零。 |
| U091 | `instNontrivialFilter` | theorem | 456 | 若 $\alpha$ 非空，则 $\alpha$ 上的滤子类非平凡（至少含两个不同元素）。 |
| U092 | `nontrivial_iff_nonempty` | theorem | 459 | 设 $\alpha$ 为类型。则 $\alpha$ 上的滤子类非平凡当且仅当 $\alpha$ 非空。 |
| U093 | `eq_sInf_of_mem_iff_exists_mem` | theorem | 466 | 设 $\mathcal{S}$ 是 $\alpha$ 上滤子的集合，$l$ 为 $\alpha$ 上的滤子。若对任意子集 $s\subseteq\alpha$ 都有 $s\in l$ 当且仅当存在 $\mathcal{F}\in\mathcal{S}$ 使 $s\in\mathcal{F}$，则 $l=\bigsqcap\mathcal{S}$。 |
| U094 | `eq_iInf_of_mem_iff_exists_mem` | theorem | 471 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上的一族滤子，$l$ 为 $\alpha$ 上的滤子。若对任意子集 $s\subseteq\alpha$ 都有 $s\in l$ 当且仅当存在 $i\in\iota$ 使 $s\in\mathcal{F}_i$，则 $l=\bigsqcap_i\mathcal{F}_i$。 |
| U095 | `eq_biInf_of_mem_iff_exists_mem` | theorem | 475 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上的一族滤子，$p$ 为指标上的性质，$l$ 为 $\alpha$ 上的滤子。若对任意子集 $s\subseteq\alpha$ 都有 $s\in l$ 当且仅当存在 $i\in\iota$ 使 $p(i)$ 且 $s\in\mathcal{F}_i$，则 $l=\bigsqcap_{i:\,p(i)}\mathcal{F}_i$（即逐个 $i$ 且条件 $p(i)$ 成立的下确界）。 |
| U096 | `iInf_sets_eq` | theorem | 480 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上的一族滤子，假设该族关于 $\ge$ 有向：对任意 $i,j\in\iota$ 存在 $k\in\iota$ 使 $\mathcal{F}_k\le\mathcal{F}_i$ 且 $\mathcal{F}_k\le\mathcal{F}_j$；又假设 $\iota$ 非空。则下确界的集合族等于各集合族之并：$(\bigsqcap_i\mathcal{F}_i)$ 的集合族 $=\bigcup_{i\in\iota}\mathcal{F}_i$ 的集合族。 |
| U097 | `mem_iInf_of_directed` | theorem | 497 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上关于 $\ge$ 有向的一族滤子（有向指对任意 $i,j$ 存在 $k$ 使 $\mathcal{F}_k\le\mathcal{F}_i$ 且 $\mathcal{F}_k\le\mathcal{F}_j$），且 $\iota$ 非空。则对任意子集 $s\subseteq\alpha$，$s\in\bigsqcap_i\mathcal{F}_i$ 当且仅当存在 $i$ 使 $s\in\mathcal{F}_i$。 |
| U098 | `mem_biInf_of_directed` | theorem | 501 | 设 $\{\mathcal{F}_i\}_{i\in\beta}$ 为 $\alpha$ 上的一族滤子，$s\subseteq\beta$ 非空，且 $s$ 上关于方向 $\ge$ 有向：对任意 $i,j\in s$ 存在 $k\in s$ 使 $\mathcal{F}_k\le\mathcal{F}_i$ 且 $\mathcal{F}_k\le\mathcal{F}_j$。则对任意 $t\subseteq\alpha$，$t\in\bigsqcap_{i\in s}\mathcal{F}_i$ 当且仅当存在 $i\in s$ 使 $t\in\mathcal{F}_i$。 |
| U099 | `biInf_sets_eq` | theorem | 506 | 设 $\{\mathcal{F}_i\}_{i\in\beta}$ 为 $\alpha$ 上的一族滤子，$s\subseteq\beta$ 非空且上有向（关于 $\ge$），则 $\bigsqcap_{i\in s}\mathcal{F}_i$ 的集合族等于 $\bigcup_{i\in s}\mathcal{F}_i$ 的集合族。 |
| U100 | `sup_join` | theorem | 510 | 设 $\mathcal{F}_1,\mathcal{F}_2$ 为滤子空间 $\mathrm{Filt}(\alpha)$ 上的滤子（即「滤子的滤子」）。则 $\bbigvee(\mathcal{F}_1)\sqcup\bbigvee(\mathcal{F}_2)=\bbigvee(\mathcal{F}_1\sqcup\mathcal{F}_2)$。 |
| U101 | `iSup_join` | theorem | 514 | 设 $\{\mathcal{F}_x\}_{x\in\iota}$ 是一族「滤子的滤子」（每个 $\mathcal{F}_x$ 是 $\mathrm{Filt}(\alpha)$ 上的滤子）。则 $\bigsqcup_x\bbigvee(\mathcal{F}_x)=\bbigvee\bigl(\bigsqcup_x\mathcal{F}_x\bigr)$。 |
| U102 | `instCoframe` | def | 519 | $\alpha$ 上的滤子偏序类 $\mathrm{Filt}(\alpha)$ 带有余框架结构：它是完备格，带有差运算 $\setminus$ 与对偶 Heyting 否定 $\neg$，并满足 (i) 对任意滤子 $a,b,c$，$a\setminus b\le c$ 当且仅当 $a\le b\sqcup c$；(ii) 对任意滤子 $a$，$\top\setminus a=\neg a$，其中 $\neg a=\mathcal{P}\bigl((\bigcap_{s\in a}s)^c\bigr)$ 是 $a$ 的核的补集所生成的主滤子。 |
| U103 | `iInf_neBot_of_directed'` | theorem | 530 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上关于 $\ge$ 有向的一族滤子，设 $\iota$ 非空，且每个 $\mathcal{F}_i$ 非零。则下确界 $\bigsqcap_i\mathcal{F}_i$ 非零。 |
| U104 | `iInf_neBot_of_directed` | theorem | 537 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上关于 $\ge$ 有向的一族滤子，设 $\alpha$ 非空，且每个 $\mathcal{F}_i$ 非零。则下确界 $\bigsqcap_i\mathcal{F}_i$ 非零。 |
| U105 | `sInf_neBot_of_directed'` | theorem | 546 | 设 $\mathcal{S}$ 是 $\alpha$ 上滤子组成的非空集合，关于 $\ge$ 有向，且 $\bot\notin\mathcal{S}$。则下确界 $\bigsqcap\mathcal{S}$ 非零。 |
| U106 | `sInf_neBot_of_directed` | theorem | 552 | 设 $\alpha$ 非空，$\mathcal{S}$ 是 $\alpha$ 上滤子组成的集合，关于 $\ge$ 有向，且 $\bot\notin\mathcal{S}$。则下确界 $\bigsqcap\mathcal{S}$ 非零。 |
| U107 | `iInf_neBot_iff_of_directed'` | theorem | 557 | 设 $\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上关于 $\ge$ 有向的一族滤子，且 $\iota$ 非空。则下确界 $\bigsqcap_i\mathcal{F}_i$ 非零当且仅当每个 $\mathcal{F}_i$ 非零。 |
| U108 | `iInf_neBot_iff_of_directed` | theorem | 561 | 设 $\alpha$ 非空，$\{\mathcal{F}_i\}_{i\in\iota}$ 为 $\alpha$ 上关于 $\ge$ 有向的一族滤子。则下确界 $\bigsqcap_i\mathcal{F}_i$ 非零当且仅当每个 $\mathcal{F}_i$ 非零。 |
| U109 | `inf_principal` | theorem | 567 | 设 $s,t$ 为 $\alpha$ 的子集。则 $\mathcal{P}(s)\sqcap\mathcal{P}(t)=\mathcal{P}(s\cap t)$。 |
| U110 | `sup_principal` | theorem | 573 | 设 $s,t$ 为 $\alpha$ 的子集。则 $\mathcal{P}(s)\sqcup\mathcal{P}(t)=\mathcal{P}(s\cup t)$。 |
| U111 | `iSup_principal` | theorem | 577 | 设 $\{s_x\}_{x\in\iota}$ 为 $\alpha$ 的一族子集。则 $\bigsqcup_x\mathcal{P}(s_x)=\mathcal{P}\bigl(\bigcup_i s_i\bigr)$。 |
| U112 | `principal_sdiff_principal` | theorem | 581 | 设 $s,t$ 为 $\alpha$ 的子集。则 $\mathcal{P}(s)\setminus\mathcal{P}(t)=\mathcal{P}(s\setminus t)$。 |
| U113 | `hnot_principal` | theorem | 585 | 设 $s$ 为 $\alpha$ 的子集。则主滤子 $\mathcal{P}(s)$ 的对偶 Heyting 否定等于 $\mathcal{P}(s^c)$，即 $\neg\mathcal{P}(s)=\mathcal{P}(s^c)$，其中 $\neg a=\mathcal{P}\bigl((\bigcap_{t\in a}t)^c\bigr)$。 |
| U114 | `principal_eq_bot_iff` | theorem | 589 | 设 $s$ 为 $\alpha$ 的子集。则 $\mathcal{P}(s)=\bot$ 当且仅当 $s=\emptyset$。 |
| U115 | `principal_neBot_iff` | theorem | 593 | 设 $s$ 为 $\alpha$ 的子集。则主滤子 $\mathcal{P}(s)$ 非零当且仅当 $s$ 非空。 |
| U116 | `principal_neBot` | theorem | 597 | 设 $s$ 为 $\alpha$ 的子集。若 $s$ 非空，则主滤子 $\mathcal{P}(s)$ 非零。 |
| U117 | `isCompl_principal` | theorem | 599 | 设 $\alpha$ 为类型，$s \subseteq \alpha$。则主滤子 $\mathcal{P}(s)$ 与主滤子 $\mathcal{P}(s^{c})$ 在滤子格中互补：$\mathcal{P}(s) \sqcap \mathcal{P}(s^{c}) = \bot$ 且 $\mathcal{P}(s) \sqcup \mathcal{P}(s^{c}) = \top$。 |
| U118 | `mem_inf_principal'` | theorem | 603 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s, t \subseteq \alpha$ 为子集。则 $s \in \mathcal{F} \sqcap \mathcal{P}(t)$ 当且仅当 $t^{c} \cup s \in \mathcal{F}$。 |
| U119 | `mem_inf_principal` | theorem | 607 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s, t \subseteq \alpha$ 为子集。则 $s \in \mathcal{F} \sqcap \mathcal{P}(t)$ 当且仅当 $\{x \in \alpha : x \in t \to x \in s\} \in \mathcal{F}$。 |
| U120 | `iSup_inf_principal` | theorem | 610 | 设 $\alpha$ 为类型，$\iota$ 为指标类型，$\mathcal{F}_{i}$（$i \in \iota$）为 $\alpha$ 上的滤子族，$s \subseteq \alpha$。则 $\bigsqcup_{i} \big(\mathcal{F}_{i} \sqcap \mathcal{P}(s)\big) = \big(\bigsqcup_{i} \mathcal{F}_{i}\big) \sqcap \mathcal{P}(s)$。 |
| U121 | `inf_principal_eq_bot` | theorem | 614 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s \subseteq \alpha$。则 $\mathcal{F} \sqcap \mathcal{P}(s) = \bot$ 当且仅当 $s^{c} \in \mathcal{F}$。 |
| U122 | `mem_of_eq_bot` | theorem | 618 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s \subseteq \alpha$。若 $\mathcal{F} \sqcap \mathcal{P}(s^{c}) = \bot$，则 $s \in \mathcal{F}$。 |
| U123 | `sdiff_mem_inf_principal_compl` | theorem | 621 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s \subseteq \alpha$ 且 $s \in \mathcal{F}$。对任意 $t \subseteq \alpha$，差集 $s \setminus t$ 属于交滤子 $\mathcal{F} \sqcap \mathcal{P}(t^{c})$。 |
| U124 | `diff_mem_inf_principal_compl` | theorem | 625 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s \subseteq \alpha$ 且 $s \in \mathcal{F}$。对任意 $t \subseteq \alpha$，差集 $s \setminus t$ 属于交滤子 $\mathcal{F} \sqcap \mathcal{P}(t^{c})$。 |
| U125 | `principal_le_iff` | theorem | 628 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s \subseteq \alpha$。则 $\mathcal{P}(s) \le \mathcal{F}$ 当且仅当每个 $\mathcal{F}$ 的大集 $V$ 都满足 $s \subseteq V$。 |
| U126 | `join_mono` | theorem | 633 | 设 $\Phi_{1}, \Phi_{2}$ 为「$\alpha$ 上的滤子」所成集合上的滤子。若 $\Phi_{1} \le \Phi_{2}$，则 $\operatorname{join}(\Phi_{1}) \le \operatorname{join}(\Phi_{2})$。这里 $\operatorname{join}(\Phi)$ 是滤子族的并：对 $u \subseteq \alpha$，$u \in \operatorname{join}(\Phi)$ 当且仅当 $\{H : u \in H\} \in \Phi$。 |
| U127 | `eventually_iff` | theorem | 638 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿 $\mathcal{F}$ 最终成立（写作 $\forall^{\mathrm{f}}_{\mathcal{F}} x,\ p(x)$）当且仅当 $\{x \in \alpha : p(x)\} \in \mathcal{F}$。 |
| U128 | `eventually_mem_set` | theorem | 641 | 设 $s \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $x \in s$ 沿 $\mathcal{F}$ 最终成立当且仅当 $s \in \mathcal{F}$。 |
| U129 | `ext'` | theorem | 645 | 设 $\mathcal{F}_{1}, \mathcal{F}_{2}$ 为 $\alpha$ 上的滤子。若对每个 $\alpha$ 上的谓词 $p$ 都有「$p$ 沿 $\mathcal{F}_{1}$ 最终成立当且仅当 $p$ 沿 $\mathcal{F}_{2}$ 最终成立」，则 $\mathcal{F}_{1} = \mathcal{F}_{2}$。 |
| U130 | `filter_mono` | theorem | 649 | 设 $\mathcal{F}_{1}, \mathcal{F}_{2}$ 为 $\alpha$ 上的滤子且 $\mathcal{F}_{1} \le \mathcal{F}_{2}$。若 $p$ 沿 $\mathcal{F}_{2}$ 最终成立，则 $p$ 沿 $\mathcal{F}_{1}$ 最终成立。 |
| U131 | `eventually_of_mem` | theorem | 653 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$U \subseteq \alpha$ 满足 $U \in \mathcal{F}$，$P$ 为 $\alpha$ 上的谓词。若对所有 $x \in U$ 有 $P(x)$，则 $P$ 沿 $\mathcal{F}$ 最终成立。 |
| U132 | `and` | theorem | 657 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$p, q$ 为 $\alpha$ 上的谓词。若 $p$ 沿 $\mathcal{F}$ 最终成立且 $q$ 沿 $\mathcal{F}$ 最终成立，则 $p \wedge q$ 沿 $\mathcal{F}$ 最终成立。 |
| U133 | `eventually_true` | theorem | 661 | 对每个 $\alpha$ 上的滤子 $\mathcal{F}$，恒真谓词沿 $\mathcal{F}$ 最终成立：$\forall^{\mathrm{f}}_{\mathcal{F}} x,\ \top$。 |
| U134 | `of_forall` | theorem | 663 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若对每个 $x \in \alpha$ 有 $p(x)$，则 $p$ 沿 $\mathcal{F}$ 最终成立。 |
| U135 | `eventually_false_iff_eq_bot` | theorem | 666 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子。则恒假谓词沿 $\mathcal{F}$ 最终成立当且仅当 $\mathcal{F} = \bot$。 |
| U136 | `eventually_const` | theorem | 670 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$P$ 为不依赖 $x$ 的命题。则 $P$ 沿 $\mathcal{F}$ 最终成立当且仅当 $P$ 为真。 |
| U137 | `const_eventuallyEq'` | theorem | 674 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$\beta$ 为类型，$a, b \in \beta$。则 $a = b$ 沿 $\mathcal{F}$ 最终成立当且仅当 $a = b$。 |
| U138 | `const_eventuallyEq` | theorem | 677 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$\beta$ 为类型，$a, b \in \beta$。则常值函数 $x \mapsto a$ 与 $x \mapsto b$ 沿 $\mathcal{F}$ 几乎处处相等当且仅当 $a = b$。 |
| U139 | `eventually_iff_exists_mem` | theorem | 681 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $p$ 沿 $\mathcal{F}$ 最终成立当且仅当存在 $v \in \mathcal{F}$ 使对所有 $y \in v$ 有 $p(y)$。 |
| U140 | `exists_mem` | theorem | 685 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 最终成立，则存在 $v \in \mathcal{F}$ 使对所有 $y \in v$ 有 $p(y)$。 |
| U141 | `mp` | theorem | 689 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 最终成立，且「$p \to q$」沿 $\mathcal{F}$ 最终成立，则 $q$ 沿 $\mathcal{F}$ 最终成立。 |
| U142 | `mono` | theorem | 693 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 最终成立，且对所有 $x$ 有 $p(x) \to q(x)$，则 $q$ 沿 $\mathcal{F}$ 最终成立。 |
| U143 | `forall_eventually_of_eventually_forall` | theorem | 698 | 设 $p$ 为 $\alpha \times \beta$ 上的谓词（记作 $p(x, y)$），$\mathcal{F}$ 为 $\alpha$ 上的滤子。若「对每个 $y \in \beta$ 有 $p(x, y)$」沿 $\mathcal{F}$ 最终成立，则对每个 $y \in \beta$，$p(x, y)$ 沿 $\mathcal{F}$ 最终成立。 |
| U144 | `eventually_and` | theorem | 702 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $p \wedge q$ 沿 $\mathcal{F}$ 最终成立当且仅当 $p$ 沿 $\mathcal{F}$ 最终成立且 $q$ 沿 $\mathcal{F}$ 最终成立。 |
| U145 | `congr` | theorem | 707 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 最终成立，且 $p \leftrightarrow q$ 沿 $\mathcal{F}$ 最终成立，则 $q$ 沿 $\mathcal{F}$ 最终成立。 |
| U146 | `eventually_congr` | theorem | 711 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p \leftrightarrow q$ 沿 $\mathcal{F}$ 最终成立，则 $p$ 沿 $\mathcal{F}$ 最终成立当且仅当 $q$ 沿 $\mathcal{F}$ 最终成立。 |
| U147 | `eventually_or_distrib_left` | theorem | 715 | 设 $P$ 为不依赖 $x$ 的命题，$q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $P \vee q(x)$ 沿 $\mathcal{F}$ 最终成立当且仅当 $P$ 为真或 $q$ 沿 $\mathcal{F}$ 最终成立。 |
| U148 | `eventually_or_distrib_right` | theorem | 720 | 设 $p$ 为 $\alpha$ 上的谓词，$Q$ 为不依赖 $x$ 的命题，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $p(x) \vee Q$ 沿 $\mathcal{F}$ 最终成立当且仅当 $p$ 沿 $\mathcal{F}$ 最终成立或 $Q$ 为真。 |
| U149 | `eventually_imp_distrib_left` | theorem | 725 | 设 $P$ 为不依赖 $x$ 的命题，$q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $P \to q(x)$ 沿 $\mathcal{F}$ 最终成立当且仅当 $P$ 为假，或 $q$ 沿 $\mathcal{F}$ 最终成立。 |
| U150 | `eventually_bot` | theorem | 729 | 对每个 $\alpha$ 上的谓词 $p$，$p$ 沿最小滤子 $\bot$ 最终成立。 |
| U151 | `eventually_top` | theorem | 733 | 对每个 $\alpha$ 上的谓词 $p$，$p$ 沿最大滤子 $\top$ 最终成立当且仅当对每个 $x \in \alpha$ 有 $p(x)$。 |
| U152 | `eventually_sup` | theorem | 737 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F}, \mathcal{G}$ 为 $\alpha$ 上的滤子。则 $p$ 沿 $\mathcal{F} \sqcup \mathcal{G}$ 最终成立当且仅当 $p$ 沿 $\mathcal{F}$ 最终成立且沿 $\mathcal{G}$ 最终成立。 |
| U153 | `eventually_sSup` | theorem | 742 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathscr{F}$ 为一族 $\alpha$ 上的滤子。则 $p$ 沿 $\bigsqcup \mathscr{F}$ 最终成立当且仅当对每个 $\mathcal{F} \in \mathscr{F}$，$p$ 沿 $\mathcal{F}$ 最终成立。 |
| U154 | `eventually_iSup` | theorem | 747 | 设 $p$ 为 $\alpha$ 上的谓词，$\iota$ 为指标类型，$\mathcal{F}_{b}$（$b \in \iota$）为 $\alpha$ 上的滤子族。则 $p$ 沿 $\bigsqcup_{b} \mathcal{F}_{b}$ 最终成立当且仅当对每个 $b \in \iota$，$p$ 沿 $\mathcal{F}_{b}$ 最终成立。 |
| U155 | `eventually_principal` | theorem | 752 | 设 $a \subseteq \alpha$，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿主滤子 $\mathcal{P}(a)$ 最终成立当且仅当对每个 $x \in a$ 有 $p(x)$。 |
| U156 | `forall_mem` | theorem | 756 | 设 $\alpha$ 为类型（宇宙层级任意），$\mathcal{F}$ 为 $\alpha$ 上的滤子，$s \subseteq \alpha$，$P$ 为 $\alpha$ 上的谓词。若 $P$ 沿 $\mathcal{F}$ 最终成立，且 $\mathcal{P}(s) \le \mathcal{F}$，则对每个 $x \in s$ 有 $P(x)$。 |
| U157 | `eventually_inf` | theorem | 760 | 设 $\mathcal{F}, \mathcal{G}$ 为 $\alpha$ 上的滤子，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿 $\mathcal{F} \sqcap \mathcal{G}$ 最终成立当且仅当存在 $s \in \mathcal{F}$ 与 $t \in \mathcal{G}$ 使对所有 $x \in s \cap t$ 有 $p(x)$。 |
| U158 | `eventually_inf_principal` | theorem | 764 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$p$ 为 $\alpha$ 上的谓词，$s \subseteq \alpha$。则 $p$ 沿 $\mathcal{F} \sqcap \mathcal{P}(s)$ 最终成立当且仅当「$x \in s \to p(x)$」沿 $\mathcal{F}$ 最终成立。 |
| U159 | `eventually_iff_all_subsets` | theorem | 768 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿 $\mathcal{F}$ 最终成立当且仅当对每个子集 $s \subseteq \alpha$，「$x \in s \to p(x)$」沿 $\mathcal{F}$ 最终成立。 |
| U160 | `frequently` | theorem | 775 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$p$ 为 $\alpha$ 上的谓词。若 $p$ 沿 $\mathcal{F}$ 最终成立，则 $p$ 沿 $\mathcal{F}$ 频繁成立。 |
| U161 | `of_forall` | theorem | 779 | 设 $\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$p$ 为 $\alpha$ 上的谓词。若对所有 $x \in \alpha$ 有 $p(x)$，则 $p$ 沿 $\mathcal{F}$ 频繁成立。 |
| U162 | `mp` | theorem | 783 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 频繁成立，且「$p \to q$」沿 $\mathcal{F}$ 最终成立，则 $q$ 沿 $\mathcal{F}$ 频繁成立。 |
| U163 | `frequently_congr` | theorem | 787 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p \leftrightarrow q$ 沿 $\mathcal{F}$ 最终成立，则 $p$ 沿 $\mathcal{F}$ 频繁成立当且仅当 $q$ 沿 $\mathcal{F}$ 频繁成立。 |
| U164 | `filter_mono` | theorem | 791 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F} \le \mathcal{G}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 频繁成立，则 $p$ 沿 $\mathcal{G}$ 频繁成立。 |
| U165 | `mono` | theorem | 795 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 频繁成立，且对所有 $x$ 有 $p(x) \to q(x)$，则 $q$ 沿 $\mathcal{F}$ 频繁成立。 |
| U166 | `and_eventually` | theorem | 800 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 频繁成立，且 $q$ 沿 $\mathcal{F}$ 最终成立，则 $p \wedge q$ 沿 $\mathcal{F}$ 频繁成立。 |
| U167 | `and_frequently` | theorem | 805 | 设 $p, q$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 最终成立，且 $q$ 沿 $\mathcal{F}$ 频繁成立，则 $p \wedge q$ 沿 $\mathcal{F}$ 频繁成立。 |
| U168 | `exists` | theorem | 809 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $p$ 沿 $\mathcal{F}$ 频繁成立，则存在 $x \in \alpha$ 使 $p(x)$。 |
| U169 | `exists` | theorem | 814 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子。若 $p$ 沿 $\mathcal{F}$ 最终成立，则存在 $x \in \alpha$ 使 $p(x)$。 |
| U170 | `frequently_iff_neBot` | theorem | 818 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿 $\mathcal{F}$ 频繁成立当且仅当交滤子 $\mathcal{F} \sqcap \mathcal{P}(\{x : p(x)\})$ 非平凡（即不等于 $\bot$）。 |
| U171 | `frequently_mem_iff_neBot` | theorem | 822 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s \subseteq \alpha$。则 $x \in s$ 沿 $\mathcal{F}$ 频繁成立当且仅当交滤子 $\mathcal{F} \sqcap \mathcal{P}(s)$ 非平凡（即不等于 $\bot$）。 |
| U172 | `frequently_iff_forall_eventually_exists_and` | theorem | 825 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $p$ 沿 $\mathcal{F}$ 频繁成立当且仅当：对每个 $\alpha$ 上的谓词 $q$，若 $q$ 沿 $\mathcal{F}$ 最终成立，则存在 $x$ 使 $p(x)$ 与 $q(x)$ 同时成立。 |
| U173 | `frequently_iff` | theorem | 830 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿 $\mathcal{F}$ 频繁成立当且仅当对每个 $U \in \mathcal{F}$，存在 $x \in U$ 使 $p(x)$。 |
| U174 | `not_eventually` | theorem | 835 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则「$p$ 沿 $\mathcal{F}$ 最终成立」不成立，当且仅当 $\neg p$ 沿 $\mathcal{F}$ 频繁成立。 |
| U175 | `not_frequently` | theorem | 839 | 设 $p$ 为 $\alpha$ 上的谓词，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则「$p$ 沿 $\mathcal{F}$ 频繁成立」不成立，当且仅当 $\neg p$ 沿 $\mathcal{F}$ 最终成立。 |
| U176 | `frequently_true_iff_neBot` | theorem | 843 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子。真命题沿 $\mathcal{F}$ 频繁成立（$\exists^{\mathcal{F}} x,\ \top$）当且仅当 $\mathcal{F}$ 是非平凡滤子，即 $\mathrm{NeBot}(\mathcal{F})$（等价地 $\mathcal{F} \ne \bot$）。 |
| U177 | `frequently_false` | theorem | 847 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子。恒假命题不可能沿 $\mathcal{F}$ 频繁成立：$\neg\,\exists^{\mathcal{F}} x,\ \bot$。 |
| U178 | `frequently_const` | theorem | 850 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$p$ 为与 $x$ 无关的命题。则 $p$ 沿 $\mathcal{F}$ 频繁成立当且仅当 $p$ 成立：$\exists^{\mathcal{F}} x,\ p \iff p$。 |
| U179 | `frequently_or_distrib` | theorem | 854 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$p, q$ 为 $\alpha$ 上的谓词。则 $\exists^{\mathcal{F}} x,\ (p(x) \vee q(x))$ 当且仅当 $(\exists^{\mathcal{F}} x,\ p(x)) \vee (\exists^{\mathcal{F}} x,\ q(x))$。 |
| U180 | `frequently_or_distrib_left` | theorem | 859 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$p$ 为与 $x$ 无关的命题，$q$ 为 $\alpha$ 上的谓词。则 $\exists^{\mathcal{F}} x,\ (p \vee q(x)) \iff p \vee \exists^{\mathcal{F}} x,\ q(x)$。 |
| U181 | `frequently_or_distrib_right` | theorem | 862 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$p$ 为 $\alpha$ 上的谓词，$q$ 为与 $x$ 无关的命题。则 $\exists^{\mathcal{F}} x,\ (p(x) \vee q) \iff (\exists^{\mathcal{F}} x,\ p(x)) \vee q$。 |
| U182 | `frequently_imp_distrib` | theorem | 865 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$p, q$ 为 $\alpha$ 上的谓词。则 $\exists^{\mathcal{F}} x,\ (p(x) \to q(x)) \iff (\forall^{\mathcal{F}} x,\ p(x)) \to \exists^{\mathcal{F}} x,\ q(x)$。 |
| U183 | `frequently_imp_distrib_left` | theorem | 869 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$p$ 为与 $x$ 无关的命题，$q$ 为 $\alpha$ 上的谓词。则 $\exists^{\mathcal{F}} x,\ (p \to q(x)) \iff p \to \exists^{\mathcal{F}} x,\ q(x)$。 |
| U184 | `frequently_imp_distrib_right` | theorem | 872 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$p$ 为 $\alpha$ 上的谓词，$q$ 为与 $x$ 无关的命题。则 $\exists^{\mathcal{F}} x,\ (p(x) \to q) \iff (\forall^{\mathcal{F}} x,\ p(x)) \to q$。 |
| U185 | `eventually_imp_distrib_right` | theorem | 876 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$p$ 为 $\alpha$ 上的谓词，$q$ 为与 $x$ 无关的命题。则 $\forall^{\mathcal{F}} x,\ (p(x) \to q) \iff (\exists^{\mathcal{F}} x,\ p(x)) \to q$。 |
| U186 | `frequently_and_distrib_left` | theorem | 880 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$p$ 为与 $x$ 无关的命题，$q$ 为 $\alpha$ 上的谓词。则 $\exists^{\mathcal{F}} x,\ (p \wedge q(x)) \iff p \wedge \exists^{\mathcal{F}} x,\ q(x)$。 |
| U187 | `frequently_and_distrib_right` | theorem | 885 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$p$ 为 $\alpha$ 上的谓词，$q$ 为与 $x$ 无关的命题。则 $\exists^{\mathcal{F}} x,\ (p(x) \wedge q) \iff (\exists^{\mathcal{F}} x,\ p(x)) \wedge q$。 |
| U188 | `frequently_bot` | theorem | 890 | 设 $\alpha$ 为类型，$p$ 为 $\alpha$ 上的谓词。则 $p$ 不可能沿最小滤子 $\bot$ 频繁成立：$\neg\,\exists^{\bot} x,\ p(x)$。 |
| U189 | `frequently_top` | theorem | 893 | 设 $\alpha$ 为类型，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿最大滤子 $\top$ 频繁成立当且仅当存在 $x$ 使 $p(x)$ 成立：$(\exists^{\top} x,\ p(x)) \iff \exists x,\ p(x)$。 |
| U190 | `frequently_principal` | theorem | 896 | 设 $\alpha$ 为类型，$a$ 为 $\alpha$ 的子集，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿主滤子 $\mathcal{P}(a)$ 频繁成立当且仅当存在 $x \in a$ 使 $p(x)$ 成立：$(\exists^{\mathcal{P}(a)} x,\ p(x)) \iff \exists x \in a,\ p(x)$。 |
| U191 | `frequently_inf_principal` | theorem | 900 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$s$ 为 $\alpha$ 的子集，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿交滤子 $\mathcal{F} \sqcap \mathcal{P}(s)$ 频繁成立当且仅当 $\exists^{\mathcal{F}} x,\ (x \in s \wedge p(x))$。 |
| U192 | `inf_principal` | theorem | 904 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$s$ 为 $\alpha$ 的子集，$p$ 为 $\alpha$ 上的谓词。若 $\exists^{\mathcal{F}} x,\ (x \in s \wedge p(x))$，则 $p$ 沿交滤子 $\mathcal{F} \sqcap \mathcal{P}(s)$ 频繁成立：$\exists^{\mathcal{F} \sqcap \mathcal{P}(s)} x,\ p(x)$。 |
| U193 | `of_inf_principal` | theorem | 904 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$s$ 为 $\alpha$ 的子集，$p$ 为 $\alpha$ 上的谓词。若 $p$ 沿交滤子 $\mathcal{F} \sqcap \mathcal{P}(s)$ 频繁成立，则 $\exists^{\mathcal{F}} x,\ (x \in s \wedge p(x))$。 |
| U194 | `frequently_sup` | theorem | 906 | 设 $\alpha$ 为类型，$\mathcal{F}, \mathcal{G}$ 为 $\alpha$ 上的滤子，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿并滤子 $\mathcal{F} \sqcup \mathcal{G}$ 频繁成立当且仅当 $(\exists^{\mathcal{F}} x,\ p(x)) \vee (\exists^{\mathcal{G}} x,\ p(x))$。 |
| U195 | `frequently_sSup` | theorem | 910 | 设 $\alpha$ 为类型，$\mathcal{S}$ 为 $\alpha$ 上滤子的集合（一族滤子），$p$ 为 $\alpha$ 上的谓词。记 $\bigvee \mathcal{S}$ 为 $\mathcal{S}$ 的上确界，则 $p$ 沿 $\bigvee \mathcal{S}$ 频繁成立当且仅当存在 $\mathcal{G} \in \mathcal{S}$ 使 $p$ 沿 $\mathcal{G}$ 频繁成立：$\exists^{\bigvee \mathcal{S}} x,\ p(x) \iff \exists \mathcal{G} \in \mathcal{S},\ \exists^{\mathcal{G}} x,\ p(x)$。 |
| U196 | `frequently_iSup` | theorem | 915 | 设 $\alpha, \beta$ 为类型，$(f_b)_{b \in \beta}$ 为 $\alpha$ 上滤子的一族，$p$ 为 $\alpha$ 上的谓词。则 $p$ 沿上确界 $\bigvee_b f_b$ 频繁成立当且仅当存在 $b$ 使 $p$ 沿 $f_b$ 频繁成立：$\exists^{\bigvee_b f_b} x,\ p(x) \iff \exists b,\ \exists^{f_b} x,\ p(x)$。 |
| U197 | `choice` | theorem | 920 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的非平凡滤子，$r$ 为 $\alpha \times \beta$ 上的关系。若 $\forall^{\mathcal{F}} x,\ \exists y,\ r(x,y)$，则存在函数 $f : \alpha \to \beta$ 使 $\forall^{\mathcal{F}} x,\ r(x, f(x))$。 |
| U198 | `skolem` | theorem | 926 | 设 $\iota$ 为类型，$(\alpha_i)_{i \in \iota}$ 为类型族且每个 $\alpha_i$ 非空；$P$ 为关系（对每个 $i$，$P(i,b)$ 是关于 $b : \alpha_i$ 的命题），$\mathcal{F}$ 为 $\iota$ 上的滤子。则 $\forall^{\mathcal{F}} i,\ \exists b,\ P(i,b)$ 当且仅当存在依赖函数 $b : \prod_{i \in \iota} \alpha_i$ 使 $\forall^{\mathcal{F}} i,\ P(i, b_i)$。 |
| U199 | `eventually` | theorem | 942 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等（$f =^{\mathcal{F}} g$），则 $\forall^{\mathcal{F}} x,\ f(x) = g(x)$。 |
| U200 | `eventuallyEq_top` | theorem | 944 | 设 $\alpha, \beta$ 为类型，$f, g : \alpha \to \beta$。则 $f$ 与 $g$ 沿最大滤子 $\top$ 最终相等当且仅当 $f = g$（逐点相等）。 |
| U201 | `rw` | theorem | 946 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$p$ 为关于 $\alpha$ 与 $\beta$ 的二元谓词。若 $f =^{\mathcal{F}} g$ 且 $\forall^{\mathcal{F}} x,\ p(x, f(x))$，则 $\forall^{\mathcal{F}} x,\ p(x, g(x))$。 |
| U202 | `eventuallyEqSet_iff` | theorem | 950 | 设 $\alpha$ 为类型，$s, t$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s$ 与 $t$ 沿 $\mathcal{F}$ 最终相等（即 $\forall^{\mathcal{F}} x,\ (x \in s) = (x \in t)$，把集合视为取值于命题的函数）当且仅当 $\forall^{\mathcal{F}} x,\ (x \in s \leftrightarrow x \in t)$。 |
| U203 | `eventuallyEq_set` | theorem | 953 | 设 $\alpha$ 为类型，$s, t$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s$ 与 $t$ 沿 $\mathcal{F}$ 最终相等当且仅当 $\forall^{\mathcal{F}} x,\ (x \in s \leftrightarrow x \in t)$。 |
| U204 | `set_eq` | theorem | 955 | 设 $\alpha$ 为类型，$s, t$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $\forall^{\mathcal{F}} x,\ (x \in s \leftrightarrow x \in t)$，则 $s$ 与 $t$ 沿 $\mathcal{F}$ 最终相等。 |
| U205 | `mem_iff` | theorem | 955 | 设 $\alpha$ 为类型，$s, t$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s$ 与 $t$ 沿 $\mathcal{F}$ 最终相等，则 $\forall^{\mathcal{F}} x,\ (x \in s \leftrightarrow x \in t)$。 |
| U206 | `eventuallyEqSet_empty` | theorem | 957 | 设 $\alpha$ 为类型，$s$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s$ 与空集沿 $\mathcal{F}$ 最终相等当且仅当 $\forall^{\mathcal{F}} x,\ x \notin s$。 |
| U207 | `eventuallyEq_empty` | theorem | 961 | 设 $\alpha$ 为类型，$s$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s$ 与空集沿 $\mathcal{F}$ 最终相等当且仅当 $\forall^{\mathcal{F}} x,\ x \notin s$。 |
| U208 | `eventuallyEqSet_univ` | theorem | 963 | 设 $\alpha$ 为类型，$s$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s$ 与全集沿 $\mathcal{F}$ 最终相等当且仅当 $s \in \mathcal{F}$。 |
| U209 | `eventuallyEq_univ` | theorem | 967 | 设 $\alpha$ 为类型，$s$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s$ 与全集沿 $\mathcal{F}$ 最终相等当且仅当 $s \in \mathcal{F}$。 |
| U210 | `exists_mem` | theorem | 969 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等，则存在 $s \in \mathcal{F}$ 使得对所有 $x \in s$ 有 $f(x) = g(x)$。 |
| U211 | `eventuallyEq_of_mem` | theorem | 973 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$s$ 为 $\alpha$ 的子集。若 $s \in \mathcal{F}$ 且对所有 $x \in s$ 有 $f(x) = g(x)$，则 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等。 |
| U212 | `eventuallyEq_iff_exists_mem` | theorem | 977 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。则 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等当且仅当存在 $s \in \mathcal{F}$ 使得对所有 $x \in s$ 有 $f(x) = g(x)$。 |
| U213 | `filter_mono` | theorem | 981 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}, \mathcal{F}'$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等，且 $\mathcal{F}' \le \mathcal{F}$（即 $\mathcal{F}$ 的每个集合都属于 $\mathcal{F}'$），则 $f$ 与 $g$ 沿 $\mathcal{F}'$ 最终相等。 |
| U214 | `refl` | theorem | 985 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f : \alpha \to \beta$。则 $f$ 与自身沿 $\mathcal{F}$ 最终相等：$f =^{\mathcal{F}} f$。 |
| U215 | `rfl` | theorem | 989 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f : \alpha \to \beta$。则 $f =^{\mathcal{F}} f$。 |
| U216 | `of_eq` | theorem | 992 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f = g$（逐点相等），则 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等。 |
| U217 | `eventuallyEq` | theorem | 993 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f = g$，则 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等。 |
| U218 | `symm` | theorem | 995 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等，则 $g$ 与 $f$ 沿 $\mathcal{F}$ 最终相等。 |
| U219 | `eventuallyEq_comm` | theorem | 999 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。则 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等当且仅当 $g$ 与 $f$ 沿 $\mathcal{F}$ 最终相等。 |
| U220 | `trans` | theorem | 1001 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g, h : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等，且 $g$ 与 $h$ 沿 $\mathcal{F}$ 最终相等，则 $f$ 与 $h$ 沿 $\mathcal{F}$ 最终相等。 |
| U221 | `congr_left` | theorem | 1006 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g, h : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等，则 $f$ 与 $h$ 沿 $\mathcal{F}$ 最终相等当且仅当 $g$ 与 $h$ 沿 $\mathcal{F}$ 最终相等。 |
| U222 | `congr_right` | theorem | 1010 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g, h : \alpha \to \beta$。若 $g$ 与 $h$ 沿 $\mathcal{F}$ 最终相等，则 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等当且仅当 $f$ 与 $h$ 沿 $\mathcal{F}$ 最终相等。 |
| U223 | `instTransForallEventuallyEq` | def | 1014 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则沿 $\mathcal{F}$ 的最终相等关系满足传递律：若 $f =^{\mathcal{F}} g$ 且 $g =^{\mathcal{F}} h$，则 $f =^{\mathcal{F}} h$。 |
| U224 | `prodMk` | theorem | 1018 | 设 $\alpha, \beta, \gamma$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f' : \alpha \to \beta$，$g, g' : \alpha \to \gamma$。若 $f$ 与 $f'$ 沿 $\mathcal{F}$ 最终相等且 $g$ 与 $g'$ 沿 $\mathcal{F}$ 最终相等，则配对函数 $x \mapsto (f(x), g(x))$ 与 $x \mapsto (f'(x), g'(x))$ 沿 $\mathcal{F}$ 最终相等。 |
| U225 | `fun_comp` | theorem | 1025 | 设 $\alpha, \beta, \gamma$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$h : \beta \to \gamma$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等，则复合 $h \circ f$ 与 $h \circ g$ 沿 $\mathcal{F}$ 最终相等。 |
| U226 | `comp₂` | theorem | 1032 | 设 $\alpha, \beta, \gamma, \delta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f' : \alpha \to \beta$，$g, g' : \alpha \to \gamma$，$h : \beta \to \gamma \to \delta$。若 $f$ 与 $f'$ 沿 $\mathcal{F}$ 最终相等且 $g$ 与 $g'$ 沿 $\mathcal{F}$ 最终相等，则 $x \mapsto h(f(x), g(x))$ 与 $x \mapsto h(f'(x), g'(x))$ 沿 $\mathcal{F}$ 最终相等。 |
| U227 | `add` | theorem | 1036 | 设 $\alpha$ 为类型，$\beta$ 为带加法的类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等且 $f'$ 与 $g'$ 沿 $\mathcal{F}$ 最终相等，则逐点和 $f + f'$ 与 $g + g'$ 沿 $\mathcal{F}$ 最终相等。 |
| U228 | `fun_add` | theorem | 1036 | 设 $\alpha$ 为类型，$\beta$ 为带加法的类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等且 $f'$ 与 $g'$ 沿 $\mathcal{F}$ 最终相等，则 $x \mapsto f(x) + f'(x)$ 与 $x \mapsto g(x) + g'(x)$ 沿 $\mathcal{F}$ 最终相等。 |
| U229 | `fun_mul` | theorem | 1036 | 设 $\alpha$ 为类型，$\beta$ 为带乘法的类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等且 $f'$ 与 $g'$ 沿 $\mathcal{F}$ 最终相等，则 $x \mapsto f(x) \cdot f'(x)$ 与 $x \mapsto g(x) \cdot g'(x)$ 沿 $\mathcal{F}$ 最终相等。 |
| U230 | `mul` | theorem | 1036 | 设 $\alpha$ 为类型，$\beta$ 为带乘法的类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等且 $f'$ 与 $g'$ 沿 $\mathcal{F}$ 最终相等，则逐点积 $f \cdot f'$ 与 $g \cdot g'$ 沿 $\mathcal{F}$ 最终相等。 |
| U231 | `add_left` | theorem | 1041 | 设 $\alpha$ 为类型，$\beta$ 为带加法的类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f_1, f_2, f_3 : \alpha \to \beta$。若 $f_1$ 与 $f_2$ 沿 $\mathcal{F}$ 最终相等，则 $f_3 + f_1$ 与 $f_3 + f_2$ 沿 $\mathcal{F}$ 最终相等。 |
| U232 | `mul_left` | theorem | 1041 | 设 $\alpha$ 为类型，$\beta$ 为带乘法的类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f_1, f_2, f_3 : \alpha \to \beta$。若 $f_1$ 与 $f_2$ 沿 $\mathcal{F}$ 最终相等，则 $f_3 \cdot f_1$ 与 $f_3 \cdot f_2$ 沿 $\mathcal{F}$ 最终相等。 |
| U233 | `add_right` | theorem | 1045 | 设 $\alpha$ 为类型，$\beta$ 为带加法的类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f_1, f_2, f_3 : \alpha \to \beta$。若 $f_1$ 与 $f_2$ 沿 $\mathcal{F}$ 最终相等，则 $f_1 + f_3$ 与 $f_2 + f_3$ 沿 $\mathcal{F}$ 最终相等。 |
| U234 | `mul_right` | theorem | 1045 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有乘法 $\cdot$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f_1, f_2, f_3 : \alpha \to \beta$。若 $f_1 =^{\mathcal{F}} f_2$，则逐点右乘 $f_3$ 之后仍有 $f_1 \cdot f_3 =^{\mathcal{F}} f_2 \cdot f_3$，其中 $(f_1 \cdot f_3)(x) = f_1(x) \cdot f_3(x)$。 |
| U235 | `const_smul` | theorem | 1049 | 设 $\alpha, \beta, \gamma$ 为类型，$\beta$ 上有 $\gamma$ 的标量乘法 $\bullet$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$c \in \gamma$。若 $f =^{\mathcal{F}} g$，则常数倍 $c \bullet f =^{\mathcal{F}} c \bullet g$，其中 $(c \bullet f)(x) = c \bullet f(x)$。 |
| U236 | `const_vadd` | theorem | 1049 | 设 $\alpha, \beta, \gamma$ 为类型，$\beta$ 上有 $\gamma$ 的向量加法 $+_{v}$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$c \in \gamma$。若 $f =^{\mathcal{F}} g$，则 $c +_{v} f =^{\mathcal{F}} c +_{v} g$，其中 $(c +_{v} f)(x) = c +_{v} f(x)$。 |
| U237 | `fun_const_smul` | theorem | 1049 | 设 $\alpha, \beta, \gamma$ 为类型，$\beta$ 上有 $\gamma$ 的标量乘法 $\bullet$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$c \in \gamma$。若 $f =^{\mathcal{F}} g$，则函数 $x \mapsto c \bullet f(x)$ 与 $x \mapsto c \bullet g(x)$ 沿 $\mathcal{F}$ 最终相等。 |
| U238 | `fun_const_vadd` | theorem | 1049 | 设 $\alpha, \beta, \gamma$ 为类型，$\beta$ 上有 $\gamma$ 的向量加法 $+_{v}$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$c \in \gamma$。若 $f =^{\mathcal{F}} g$，则函数 $x \mapsto c +_{v} f(x)$ 与 $x \mapsto c +_{v} g(x)$ 沿 $\mathcal{F}$ 最终相等。 |
| U239 | `fun_pow_const` | theorem | 1049 | 设 $\alpha, \beta, \gamma$ 为类型，$\beta$ 上带有以 $\gamma$ 为指数的幂运算，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$c \in \gamma$。若 $f =^{\mathcal{F}} g$，则函数 $x \mapsto f(x)^{c}$ 与 $x \mapsto g(x)^{c}$ 沿 $\mathcal{F}$ 最终相等。 |
| U240 | `pow_const` | theorem | 1049 | 设 $\alpha, \beta, \gamma$ 为类型，$\beta$ 上带有以 $\gamma$ 为指数的幂运算，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$c \in \gamma$。若 $f =^{\mathcal{F}} g$，则 $f^{c} =^{\mathcal{F}} g^{c}$，其中 $(f^{c})(x) = f(x)^{c}$。 |
| U241 | `fun_inv` | theorem | 1054 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有求逆运算 ${}^{-1}$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$，则函数 $x \mapsto (f(x))^{-1}$ 与 $x \mapsto (g(x))^{-1}$ 沿 $\mathcal{F}$ 最终相等。 |
| U242 | `fun_neg` | theorem | 1054 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有取负运算 $-$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$，则函数 $x \mapsto -f(x)$ 与 $x \mapsto -g(x)$ 沿 $\mathcal{F}$ 最终相等。 |
| U243 | `inv` | theorem | 1054 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有求逆运算 ${}^{-1}$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$，则逐点求逆 $f^{-1} =^{\mathcal{F}} g^{-1}$，其中 $(f^{-1})(x) = (f(x))^{-1}$。 |
| U244 | `neg` | theorem | 1054 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有取负运算 $-$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$，则 $-f =^{\mathcal{F}} -g$，其中 $(-f)(x) = -f(x)$。 |
| U245 | `div` | theorem | 1058 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有除法 $/$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$ 且 $f' =^{\mathcal{F}} g'$，则逐点相除 $f / f' =^{\mathcal{F}} g / g'$。 |
| U246 | `fun_div` | theorem | 1058 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有除法 $/$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$ 且 $f' =^{\mathcal{F}} g'$，则函数 $x \mapsto f(x)/f'(x)$ 与 $x \mapsto g(x)/g'(x)$ 沿 $\mathcal{F}$ 最终相等。 |
| U247 | `fun_sub` | theorem | 1058 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有减法 $-$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$ 且 $f' =^{\mathcal{F}} g'$，则函数 $x \mapsto f(x) - f'(x)$ 与 $x \mapsto g(x) - g'(x)$ 沿 $\mathcal{F}$ 最终相等。 |
| U248 | `sub` | theorem | 1058 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有减法 $-$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$ 且 $f' =^{\mathcal{F}} g'$，则 $f - f' =^{\mathcal{F}} g - g'$。 |
| U249 | `smul` | theorem | 1063 | 设 $\alpha, \beta, \kappa$ 为类型，$\beta$ 上有 $\kappa$ 的标量乘法 $\bullet$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f' : \alpha \to \kappa$，$g, g' : \alpha \to \beta$。若 $f =^{\mathcal{F}} f'$ 且 $g =^{\mathcal{F}} g'$，则逐点标量乘法 $f \bullet g =^{\mathcal{F}} f' \bullet g'$，其中 $(f \bullet g)(x) = f(x) \bullet g(x)$。 |
| U250 | `vadd` | theorem | 1063 | 设 $\alpha, \beta, \kappa$ 为类型，$\beta$ 上有 $\kappa$ 的向量加法 $+_{v}$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f' : \alpha \to \kappa$，$g, g' : \alpha \to \beta$。若 $f =^{\mathcal{F}} f'$ 且 $g =^{\mathcal{F}} g'$，则逐点向量加法 $f +_{v} g =^{\mathcal{F}} f' +_{v} g'$，其中 $(f +_{v} g)(x) = f(x) +_{v} g(x)$。 |
| U251 | `fun_star` | theorem | 1068 | 设 $\alpha$ 与 $R$ 为类型，$R$ 上带有星号运算 $\star$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to R$。若 $f =^{\mathcal{F}} g$，则函数 $x \mapsto (f(x))^{\star}$ 与 $x \mapsto (g(x))^{\star}$ 沿 $\mathcal{F}$ 最终相等。 |
| U252 | `star` | theorem | 1068 | 设 $\alpha$ 与 $R$ 为类型，$R$ 上带有星号运算 $\star$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to R$。若 $f =^{\mathcal{F}} g$，则逐点星号 $f^{\star} =^{\mathcal{F}} g^{\star}$，其中 $(f^{\star})(x) = (f(x))^{\star}$。 |
| U253 | `sup` | theorem | 1072 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有二元运算 $\sqcup$（取大），$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f =^{\mathcal{F}} f'$ 且 $g =^{\mathcal{F}} g'$，则 $f \sqcup g =^{\mathcal{F}} f' \sqcup g'$，其中 $(f \sqcup g)(x) = f(x) \sqcup g(x)$。 |
| U254 | `inf` | theorem | 1077 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有二元运算 $\sqcap$（取小），$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f =^{\mathcal{F}} f'$ 且 $g =^{\mathcal{F}} g'$，则 $f \sqcap g =^{\mathcal{F}} f' \sqcap g'$，其中 $(f \sqcap g)(x) = f(x) \sqcap g(x)$。 |
| U255 | `preimage` | theorem | 1082 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$，$s \subseteq \beta$。若 $f =^{\mathcal{F}} g$，则 $f^{-1}(s) =^{\mathcal{F}} g^{-1}(s)$，即对最终所有的 $x$，$x \in f^{-1}(s)$ 与 $x \in g^{-1}(s)$ 等价。 |
| U256 | `filter_mono` | theorem | 1090 | 设 $s, t \subseteq \alpha$，$\mathcal{F}, \mathcal{F}'$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $\mathcal{F}' \le \mathcal{F}$（即 $\mathcal{F}'$ 比 $\mathcal{F}$ 细：$\mathcal{F}$ 的每个集合都属于 $\mathcal{F}'$），则 $s =^{\mathcal{F}'} t$。 |
| U257 | `refl` | theorem | 1094 | 对任意类型 $\alpha$、任意滤子 $\mathcal{F}$ 与任意子集 $s \subseteq \alpha$，有 $s =^{\mathcal{F}} s$。 |
| U258 | `rfl` | theorem | 1097 | 设 $s \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，则 $s =^{\mathcal{F}} s$。 |
| U259 | `of_eq` | theorem | 1099 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s = t$，则 $s =^{\mathcal{F}} t$。 |
| U260 | `symm` | theorem | 1101 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$，则 $t =^{\mathcal{F}} s$。 |
| U261 | `trans` | theorem | 1104 | 设 $s, t, u \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $t =^{\mathcal{F}} u$，则 $s =^{\mathcal{F}} u$。 |
| U262 | `instIsTransSet` | theorem | 1107 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则关系 $R(s,t) \iff s =^{\mathcal{F}} t$ 在 $\alpha$ 的子集类上是传递的：对任意 $s, t, u \subseteq \alpha$，$s =^{\mathcal{F}} t$ 与 $t =^{\mathcal{F}} u$ 蕴含 $s =^{\mathcal{F}} u$。 |
| U263 | `congr_left` | theorem | 1110 | 设 $s, t, u \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$，则 $s =^{\mathcal{F}} u \iff t =^{\mathcal{F}} u$。 |
| U264 | `congr_right` | theorem | 1112 | 设 $s, t, u \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $t =^{\mathcal{F}} u$，则 $s =^{\mathcal{F}} t \iff s =^{\mathcal{F}} u$。 |
| U265 | `subset` | theorem | 1114 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$，则 $s \le^{\mathcal{F}} t$，即 $\forall^{\mathcal{F}} x,\ x \in s \to x \in t$。 |
| U266 | `superset` | theorem | 1116 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$，则 $t \le^{\mathcal{F}} s$，即 $\forall^{\mathcal{F}} x,\ x \in t \to x \in s$。 |
| U267 | `inter` | theorem | 1118 | 设 $s, t, s', t' \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $s' =^{\mathcal{F}} t'$，则 $s \cap s' =^{\mathcal{F}} t \cap t'$。 |
| U268 | `union` | theorem | 1122 | 设 $s, t, s', t' \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $s' =^{\mathcal{F}} t'$，则 $s \cup s' =^{\mathcal{F}} t \cup t'$。 |
| U269 | `compl` | theorem | 1126 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$，则 $s^{c} =^{\mathcal{F}} t^{c}$。 |
| U270 | `diff` | theorem | 1129 | 设 $s, t, s', t' \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $s' =^{\mathcal{F}} t'$，则 $s \setminus s' =^{\mathcal{F}} t \setminus t'$。 |
| U271 | `symmDiff` | theorem | 1133 | 设 $s, t, s', t' \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $s' =^{\mathcal{F}} t'$，则对称差 $s \triangle s' =^{\mathcal{F}} t \triangle t'$。 |
| U272 | `mem_iff` | theorem | 1140 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s =^{\mathcal{F}} t$ 当且仅当 $\forall^{\mathcal{F}} x,\ x \in s \leftrightarrow x \in t$。 |
| U273 | `inter` | theorem | 1141 | 设 $s, t, s', t' \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $s' =^{\mathcal{F}} t'$，则 $s \cap s' =^{\mathcal{F}} t \cap t'$。 |
| U274 | `union` | theorem | 1142 | 设 $s, t, s', t' \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $s' =^{\mathcal{F}} t'$，则 $s \cup s' =^{\mathcal{F}} t \cup t'$。 |
| U275 | `compl` | theorem | 1143 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$，则 $s^{c} =^{\mathcal{F}} t^{c}$。 |
| U276 | `diff` | theorem | 1144 | 设 $s, t, s', t' \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $s' =^{\mathcal{F}} t'$，则 $s \setminus s' =^{\mathcal{F}} t \setminus t'$。 |
| U277 | `symmDiff` | theorem | 1145 | 设 $s, t, s', t' \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s =^{\mathcal{F}} t$ 且 $s' =^{\mathcal{F}} t'$，则对称差 $s \triangle s' =^{\mathcal{F}} t \triangle t'$。 |
| U278 | `eventuallyEqSet_comm` | theorem | 1147 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s =^{\mathcal{F}} t \iff t =^{\mathcal{F}} s$。 |
| U279 | `inter_eventuallyEqSet_left` | theorem | 1150 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s \cap t =^{\mathcal{F}} s$ 当且仅当 $\forall^{\mathcal{F}} x,\ x \in s \to x \in t$。 |
| U280 | `inter_eventuallyEq_left` | theorem | 1154 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s \cap t =^{\mathcal{F}} s$ 当且仅当 $\forall^{\mathcal{F}} x,\ x \in s \to x \in t$。 |
| U281 | `inter_eventuallyEqSet_right` | theorem | 1156 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s \cap t =^{\mathcal{F}} t$ 当且仅当 $\forall^{\mathcal{F}} x,\ x \in t \to x \in s$。 |
| U282 | `inter_eventuallyEq_right` | theorem | 1160 | 设 $s, t \subseteq \alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则 $s \cap t =^{\mathcal{F}} t$ 当且仅当 $\forall^{\mathcal{F}} x,\ x \in t \to x \in s$。 |
| U283 | `eventuallyEq_principal` | theorem | 1162 | 设 $s \subseteq \alpha$，$f, g : \alpha \to \beta$。则 $f$ 与 $g$ 沿 $s$ 的主滤子 $\mathcal{P}_s$ 最终相等，当且仅当 $f$ 与 $g$ 在 $s$ 上逐点相等，即 $\forall x \in s,\ f(x) = g(x)$。 |
| U284 | `eventuallyEq_inf_principal_iff` | theorem | 1166 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s \subseteq \alpha$，$f, g : \alpha \to \beta$。则 $f$ 与 $g$ 沿交滤子 $\mathcal{F} \sqcap \mathcal{P}_s$ 最终相等，当且仅当 $\forall^{\mathcal{F}} x,\ x \in s \to f(x) = g(x)$。 |
| U285 | `sub_eq` | theorem | 1170 | 设 $\beta$ 为加法群，$\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$，则逐点差 $f - g$ 沿 $\mathcal{F}$ 最终等于零函数：$f - g =^{\mathcal{F}} 0$。 |
| U286 | `eventuallyEq_iff_sub` | theorem | 1173 | 设 $\beta$ 为加法群，$\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。则 $f =^{\mathcal{F}} g$ 当且仅当 $f - g =^{\mathcal{F}} 0$。 |
| U287 | `eventuallyEq_iff_all_subsets` | theorem | 1177 | 设 $\alpha, \beta$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。则 $f =^{\mathcal{F}} g$ 当且仅当对每个子集 $s \subseteq \alpha$，都有 $\forall^{\mathcal{F}} x,\ x \in s \to f(x) = g(x)$。 |
| U288 | `congr` | theorem | 1185 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有二元关系 $\le$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f \le^{\mathcal{F}} g$、$f =^{\mathcal{F}} f'$ 且 $g =^{\mathcal{F}} g'$，则 $f' \le^{\mathcal{F}} g'$。 |
| U289 | `eventuallyLE_congr` | theorem | 1190 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有二元关系 $\le$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, f', g, g' : \alpha \to \beta$。若 $f =^{\mathcal{F}} f'$ 且 $g =^{\mathcal{F}} g'$，则 $f \le^{\mathcal{F}} g \iff f' \le^{\mathcal{F}} g'$。 |
| U290 | `eventuallyLE_iff_all_subsets` | theorem | 1195 | 设 $\alpha, \beta$ 为类型，$\beta$ 上带有二元关系 $\le$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。则 $f \le^{\mathcal{F}} g$ 当且仅当对每个子集 $s \subseteq \alpha$，都有 $\forall^{\mathcal{F}} x,\ x \in s \to f(x) \le g(x)$。 |
| U291 | `ge` | theorem | 1206 | 设 $\beta$ 为预序，$\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$，则 $g \le^{\mathcal{F}} f$。 |
| U292 | `le` | theorem | 1206 | 设 $\beta$ 为预序，$\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。若 $f =^{\mathcal{F}} g$，则 $f \le^{\mathcal{F}} g$。 |
| U293 | `refl` | theorem | 1210 | 设 $\alpha,\beta$ 为类型，$\beta$ 上给定前序 $\le$，$\mathcal{F}$ 为 $\alpha$ 上的滤子。则对任意函数 $f:\alpha\to\beta$，有 $f \le^{\mathcal{F}} f$，即 $\forall^{\mathcal{F}} x,\ f(x)\le f(x)$。 |
| U294 | `rfl` | theorem | 1214 | 设 $\beta$ 为前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f:\alpha\to\beta$。则 $f \le^{\mathcal{F}} f$。 |
| U295 | `trans` | theorem | 1217 | 设 $\beta$ 为前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g,h:\alpha\to\beta$。若 $f \le^{\mathcal{F}} g$ 且 $g \le^{\mathcal{F}} h$，则 $f \le^{\mathcal{F}} h$。 |
| U296 | `instTransForallEventuallyLE` | def | 1221 | 设 $\beta$ 为前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。函数之间的最终不等关系在 $\alpha\to\beta$ 上可传递：由 $f\le^{\mathcal{F}}g$ 与 $g\le^{\mathcal{F}}h$ 可得 $f\le^{\mathcal{F}}h$。本单元把这一传递性登记为关系复合的实例。 |
| U297 | `trans_le` | theorem | 1224 | 设 $\beta$ 为前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g,h:\alpha\to\beta$。若 $f=^{\mathcal{F}}g$ 且 $g\le^{\mathcal{F}}h$，则 $f\le^{\mathcal{F}}h$。 |
| U298 | `instTransForallEventuallyEqEventuallyLE` | def | 1227 | 设 $\beta$ 为前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。复合『先最终相等、再最终不等』的结果仍是最终不等：由 $f=^{\mathcal{F}}g$ 与 $g\le^{\mathcal{F}}h$ 可得 $f\le^{\mathcal{F}}h$。本单元登记该复合的传递性实例。 |
| U299 | `trans_eq` | theorem | 1230 | 设 $\beta$ 为前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g,h:\alpha\to\beta$。若 $f\le^{\mathcal{F}}g$ 且 $g=^{\mathcal{F}}h$，则 $f\le^{\mathcal{F}}h$。 |
| U300 | `instTransForallEventuallyLEEventuallyEq` | def | 1233 | 设 $\beta$ 为前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。复合『先最终不等、再最终相等』的结果仍是最终不等：由 $f\le^{\mathcal{F}}g$ 与 $g=^{\mathcal{F}}h$ 可得 $f\le^{\mathcal{F}}h$。本单元登记该复合的传递性实例。 |
| U301 | `antisymm` | theorem | 1240 | 设 $\beta$ 为偏序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$。若 $f\le^{\mathcal{F}}g$ 且 $g\le^{\mathcal{F}}f$，则 $f=^{\mathcal{F}}g$。 |
| U302 | `eventuallyLE_antisymm_iff` | theorem | 1245 | 设 $\beta$ 为偏序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$。则 $f=^{\mathcal{F}}g$ 当且仅当 $f\le^{\mathcal{F}}g$ 且 $g\le^{\mathcal{F}}f$。 |
| U303 | `ge_iff_eq` | theorem | 1250 | 设 $\beta$ 为偏序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$，且已知 $f\le^{\mathcal{F}}g$。则 $g\le^{\mathcal{F}}f$ 当且仅当 $f=^{\mathcal{F}}g$。 |
| U304 | `ge_iff_eq'` | theorem | 1250 | 设 $\beta$ 为偏序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$，且已知 $g\le^{\mathcal{F}}f$。则 $f\le^{\mathcal{F}}g$ 当且仅当 $f=^{\mathcal{F}}g$。 |
| U305 | `ne_of_gt` | theorem | 1255 | 设 $\beta$ 为前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$。若 $\forall^{\mathcal{F}}x,\ g(x)<f(x)$，则 $\forall^{\mathcal{F}}x,\ f(x)\ne g(x)$。 |
| U306 | `ne_of_lt` | theorem | 1255 | 设 $\beta$ 为前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$。若 $\forall^{\mathcal{F}}x,\ f(x)<g(x)$，则 $\forall^{\mathcal{F}}x,\ f(x)\ne g(x)$。 |
| U307 | `ne_bot_of_gt` | theorem | 1260 | 设 $\beta$ 为有最小元 $\bot$ 的前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$。若 $\forall^{\mathcal{F}}x,\ g(x)<f(x)$，则 $\forall^{\mathcal{F}}x,\ f(x)\ne\bot$。 |
| U308 | `ne_top_of_lt` | theorem | 1260 | 设 $\beta$ 为有最大元 $\top$ 的前序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$。若 $\forall^{\mathcal{F}}x,\ f(x)<g(x)$，则 $\forall^{\mathcal{F}}x,\ f(x)\ne\top$。 |
| U309 | `bot_lt_of_ne` | theorem | 1265 | 设 $\beta$ 为有最小元 $\bot$ 的偏序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f:\alpha\to\beta$。若 $\forall^{\mathcal{F}}x,\ f(x)\ne\bot$，则 $\forall^{\mathcal{F}}x,\ \bot<f(x)$。 |
| U310 | `lt_top_of_ne` | theorem | 1265 | 设 $\beta$ 为有最大元 $\top$ 的偏序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f:\alpha\to\beta$。若 $\forall^{\mathcal{F}}x,\ f(x)\ne\top$，则 $\forall^{\mathcal{F}}x,\ f(x)<\top$。 |
| U311 | `bot_lt_iff_ne_bot` | theorem | 1270 | 设 $\beta$ 为有最小元 $\bot$ 的偏序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f:\alpha\to\beta$。则 $\forall^{\mathcal{F}}x,\ \bot<f(x)$ 当且仅当 $\forall^{\mathcal{F}}x,\ f(x)\ne\bot$。 |
| U312 | `lt_top_iff_ne_top` | theorem | 1270 | 设 $\beta$ 为有最大元 $\top$ 的偏序集，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f:\alpha\to\beta$。则 $\forall^{\mathcal{F}}x,\ f(x)<\top$ 当且仅当 $\forall^{\mathcal{F}}x,\ f(x)\ne\top$。 |
| U313 | `eventually` | theorem | 1278 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$，则 $\forall^{\mathcal{F}}x,\ x\in s\to x\in t$。 |
| U314 | `filter_mono` | theorem | 1280 | 设 $\mathcal{F},\mathcal{F}'$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$ 且 $\mathcal{F}'\le\mathcal{F}$，则 $s\le^{\mathcal{F}'}t$。 |
| U315 | `refl` | theorem | 1284 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s\subseteq\alpha$。则 $s\le^{\mathcal{F}}s$。 |
| U316 | `rfl` | theorem | 1287 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s\subseteq\alpha$。则 $s\le^{\mathcal{F}}s$。 |
| U317 | `trans` | theorem | 1289 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t,u\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$ 且 $t\le^{\mathcal{F}}u$，则 $s\le^{\mathcal{F}}u$。 |
| U318 | `instTransSet` | def | 1292 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子。子集之间的最终包含关系在 $\mathcal{P}(\alpha)$ 上可传递：由 $s\le^{\mathcal{F}}t$ 与 $t\le^{\mathcal{F}}u$ 可得 $s\le^{\mathcal{F}}u$。本单元把它登记为关系复合的实例。 |
| U319 | `antisymm` | theorem | 1296 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$ 且 $t\le^{\mathcal{F}}s$，则 $s=^{\mathcal{F}}t$（即沿 $\mathcal{F}$ 最终 $x\in s\leftrightarrow x\in t$）。 |
| U320 | `inter` | theorem | 1298 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t,s',t'\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$ 且 $s'\le^{\mathcal{F}}t'$，则 $s\cap s'\le^{\mathcal{F}}t\cap t'$。 |
| U321 | `union` | theorem | 1302 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t,s',t'\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$ 且 $s'\le^{\mathcal{F}}t'$，则 $s\cup s'\le^{\mathcal{F}}t\cup t'$。 |
| U322 | `compl` | theorem | 1306 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$，则 $t^{c}\le^{\mathcal{F}}s^{c}$。 |
| U323 | `diff` | theorem | 1309 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t,s',t'\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$ 且 $t'\le^{\mathcal{F}}s'$，则 $s\setminus s'\le^{\mathcal{F}}t\setminus t'$。 |
| U324 | `inter` | theorem | 1315 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t,s',t'\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$ 且 $s'\le^{\mathcal{F}}t'$，则 $s\cap s'\le^{\mathcal{F}}t\cap t'$。 |
| U325 | `union` | theorem | 1316 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t,s',t'\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$ 且 $s'\le^{\mathcal{F}}t'$，则 $s\cup s'\le^{\mathcal{F}}t\cup t'$。 |
| U326 | `compl` | theorem | 1317 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$，则 $t^{c}\le^{\mathcal{F}}s^{c}$。 |
| U327 | `diff` | theorem | 1318 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t,s',t'\subseteq\alpha$。若 $s\le^{\mathcal{F}}t$ 且 $t'\le^{\mathcal{F}}s'$，则 $s\setminus s'\le^{\mathcal{F}}t\setminus t'$。 |
| U328 | `eventuallySubset_iff_mem_inf_principal` | theorem | 1320 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$，记 $\mathfrak{P}(s)$ 为 $s$ 生成的主滤子（其集合恰是 $s$ 的超集）。则 $s\le^{\mathcal{F}}t$ 当且仅当 $t\in\mathcal{F}\sqcap\mathfrak{P}(s)$。 |
| U329 | `set_eventuallyLE_iff_mem_inf_principal` | theorem | 1324 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$，$\mathfrak{P}(s)$ 为 $s$ 生成的主滤子。则 $s\le^{\mathcal{F}}t$ 当且仅当 $t\in\mathcal{F}\sqcap\mathfrak{P}(s)$。 |
| U330 | `eventuallySubset_iff_inf_principal_le` | theorem | 1327 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。则 $s\le^{\mathcal{F}}t$ 当且仅当 $\mathcal{F}\sqcap\mathfrak{P}(s)\le\mathcal{F}\sqcap\mathfrak{P}(t)$。 |
| U331 | `set_eventuallyLE_iff_inf_principal_le` | theorem | 1332 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。则 $s\le^{\mathcal{F}}t$ 当且仅当 $\mathcal{F}\sqcap\mathfrak{P}(s)\le\mathcal{F}\sqcap\mathfrak{P}(t)$。 |
| U332 | `eventuallySubset_antisymm_iff` | theorem | 1335 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。则 $s=^{\mathcal{F}}t$ 当且仅当 $s\le^{\mathcal{F}}t$ 且 $t\le^{\mathcal{F}}s$。 |
| U333 | `eventuallyEqSet_iff_inf_principal` | theorem | 1339 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。则 $s=^{\mathcal{F}}t$ 当且仅当 $\mathcal{F}\sqcap\mathfrak{P}(s)=\mathcal{F}\sqcap\mathfrak{P}(t)$。 |
| U334 | `set_eventuallyEq_iff_inf_principal` | theorem | 1343 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。则 $s=^{\mathcal{F}}t$ 当且仅当 $\mathcal{F}\sqcap\mathfrak{P}(s)=\mathcal{F}\sqcap\mathfrak{P}(t)$。 |
| U335 | `inf` | theorem | 1346 | 设 $\beta$ 为有二元下确界 $\sqcap$ 的半格，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f_1,f_2,g_1,g_2:\alpha\to\beta$。若 $f_2\le^{\mathcal{F}}f_1$ 且 $g_2\le^{\mathcal{F}}g_1$，则 $f_2\sqcap g_2\le^{\mathcal{F}}f_1\sqcap g_1$。 |
| U336 | `sup` | theorem | 1346 | 设 $\beta$ 为有二元上确界 $\sqcup$ 的半格，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f_1,f_2,g_1,g_2:\alpha\to\beta$。若 $f_1\le^{\mathcal{F}}f_2$ 且 $g_1\le^{\mathcal{F}}g_2$，则 $f_1\sqcup g_1\le^{\mathcal{F}}f_2\sqcup g_2$。 |
| U337 | `le_inf` | theorem | 1351 | 设 $\beta$ 为有二元下确界 $\sqcap$ 的半格，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g,h:\alpha\to\beta$。若 $h\le^{\mathcal{F}}f$ 且 $h\le^{\mathcal{F}}g$，则 $h\le^{\mathcal{F}}f\sqcap g$。 |
| U338 | `sup_le` | theorem | 1351 | 设 $\beta$ 为有二元上确界 $\sqcup$ 的半格，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g,h:\alpha\to\beta$。若 $f\le^{\mathcal{F}}h$ 且 $g\le^{\mathcal{F}}h$，则 $f\sqcup g\le^{\mathcal{F}}h$。 |
| U339 | `inf_le_of_left_le` | theorem | 1356 | 设 $\beta$ 为有二元下确界 $\sqcap$ 的半格，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g,h:\alpha\to\beta$。若 $f\le^{\mathcal{F}}h$，则 $f\sqcap g\le^{\mathcal{F}}h$。 |
| U340 | `le_sup_of_le_left` | theorem | 1356 | 设 $\beta$ 为有二元上确界 $\sqcup$ 的半格，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g,h:\alpha\to\beta$。若 $h\le^{\mathcal{F}}f$，则 $h\le^{\mathcal{F}}f\sqcup g$。 |
| U341 | `inf_le_of_right_le` | theorem | 1361 | 设 $\beta$ 为有二元下确界 $\sqcap$ 的半格，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g,h:\alpha\to\beta$。若 $g\le^{\mathcal{F}}h$，则 $f\sqcap g\le^{\mathcal{F}}h$。 |
| U342 | `le_sup_of_le_right` | theorem | 1361 | 设 $\beta$ 为有二元上确界 $\sqcup$ 的半格，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g,h:\alpha\to\beta$。若 $h\le^{\mathcal{F}}g$，则 $h\le^{\mathcal{F}}f\sqcup g$。 |
| U343 | `join_le` | theorem | 1366 | 设 $\alpha$ 为类型，$\mathscr{U}$ 为『由 $\alpha$ 上滤子组成的滤子』，$\mathcal{F}$ 为 $\alpha$ 上的滤子。记 $\bigsqcup\mathscr{U}$ 为 $\mathscr{U}$ 作为滤子族在滤子格中的上确界（其集合为 $\{X: \forall^{\mathscr{U}}\mathcal{G},\ X\in\mathcal{G}\}$）。若 $\forall^{\mathscr{U}}\mathcal{G},\ \mathcal{G}\le\mathcal{F}$，则 $\bigsqcup\mathscr{U}\le\mathcal{F}$。 |
| U344 | `eventuallyEq` | theorem | 1375 | 设 $\alpha,\beta$ 为类型，$s\subseteq\alpha$，$f,g:\alpha\to\beta$。若 $f,g$ 在 $s$ 上逐点相等（即 $\forall x\in s,\ f(x)=g(x)$），则 $f$ 与 $g$ 沿 $s$ 生成的主滤子最终相等：$f=^{\mathfrak{P}(s)}g$。 |
| U345 | `eventuallyEq_of_mem` | theorem | 1378 | 设 $\alpha,\beta$ 为类型，$s\subseteq\alpha$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$。若 $f,g$ 在 $s$ 上逐点相等，且 $s\in\mathcal{F}$，则 $f=^{\mathcal{F}}g$。 |
| U346 | `eventuallySubset` | theorem | 1382 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。若 $s\subseteq t$，则 $s\le^{\mathcal{F}}t$。 |
| U347 | `eventuallyLE` | theorem | 1385 | 设 $\alpha,\beta$ 为类型，$\beta$ 上给定预序 $\le$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$。若 $f\le g$ 逐点成立，则 $f\le^{\mathcal{F}}g$。 |
| U348 | `of_subset` | theorem | 1388 | 设 $\alpha$ 为类型，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$s,t\subseteq\alpha$。若 $s\subseteq t$，则 $s\le^{\mathcal{F}}t$。 |
| U349 | `of_le` | theorem | 1389 | 设 $\alpha,\beta$ 为类型，$\beta$ 上给定预序 $\le$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f,g:\alpha\to\beta$。若 $f\le g$ 逐点成立，则 $f\le^{\mathcal{F}}g$。 |
| U350 | `compl_mem_comk` | theorem | 1395 | 设 $\alpha$ 为类型，$p$ 为 $\alpha$ 的子集上的一个性质，满足：$p(\varnothing)$；$p$ 对向子集缩减封闭（若 $p(t)$ 且 $s\subseteq t$，则 $p(s)$）；$p$ 对并封闭（若 $p(s)$ 且 $p(t)$，则 $p(s\cup t)$）。记 $\mathcal{K}_p$ 为由满足 $p$ 的集合的补集所构成的滤子（$\mathcal{K}_p$ 的集合恰为 $\{u: p(u^{c})\}$）。则对任意 $s\subseteq\alpha$，$s^{c}\in\mathcal{K}_p$ 当且仅当 $p(s)$。 |