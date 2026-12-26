# full statement inventory

module: `Mathlib.Order.Filter.Defs`

| ID | source name | kind | line | statement |
|---|---|---|---|---|
| U001 | `Filter` | structure | 74 | 设 $\alpha$ 为类型。$\alpha$ 上的滤子 $\mathcal{F}$ 由一族 $\alpha$ 的子集给出，即一个集合族 $F \subseteq \mathcal{P}(\alpha)$，并满足三条公理：其一，全集 $\alpha$ 属于 $F$；其二，若 $x \in F$ 且 $x \subseteq y$，则 $y \in F$（向上封闭）；其三，若 $x \in F$ 且 $y \in F$，则 $x \cap y \in F$（二元交封闭）。这里不排除 $F = \mathcal{P}(\alpha)$：允许全体子集构成一个滤子，因此不要求滤子非真。 |
| U002 | `filter_eq` | theorem | 88 | 设 $\mathcal{F}, \mathcal{G}$ 是 $\alpha$ 上的滤子。若它们的底层集合族相等，即 $\mathcal{F}.sets = \mathcal{G}.sets$，则 $\mathcal{F} = \mathcal{G}$。 |
| U003 | `instMembership` | instance | 92 | 对任意类型 $\alpha$，在 $\alpha$ 的子集与 $\alpha$ 上的滤子之间定义属于关系：对滤子 $\mathcal{F}$ 与子集 $s$，规定 $s \in \mathcal{F}$ 当且仅当 $s$ 属于 $\mathcal{F}$ 的底层集合族，即 $s \in \mathcal{F}.sets$。 |
| U004 | `ext` | theorem | 95 | 设 $\mathcal{F}, \mathcal{G}$ 为 $\alpha$ 上的滤子。若对每个子集 $s$，$s \in \mathcal{F}$ 与 $s \in \mathcal{G}$ 等价，则 $\mathcal{F} = \mathcal{G}$。 |
| U005 | `mem_mk` | theorem | 98 | 设 $t$ 是 $\alpha$ 的子集族，且 $h_1, h_2, h_3$ 分别是使 $t$ 满足含全集、向上封闭、二元交封闭三条公理的证明。则由这些数据构造出的滤子 $\mathrm{mk}(t, h_1, h_2, h_3)$ 满足：对每个子集 $s$，$s \in \mathrm{mk}(t, h_1, h_2, h_3)$ 当且仅当 $s \in t$。 |
| U006 | `mem_sets` | theorem | 102 | 对任意滤子 $\mathcal{F}$ 与子集 $s$，$s$ 属于 $\mathcal{F}$ 的底层集合族当且仅当 $s$ 属于 $\mathcal{F}$。 |
| U007 | `univ_mem` | theorem | 106 | 对 $\alpha$ 上的任意滤子 $\mathcal{F}$，全集 $\alpha$ 属于 $\mathcal{F}$。 |
| U008 | `mem_of_superset` | theorem | 110 | 设 $x, y$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $x \in \mathcal{F}$ 且 $x \subseteq y$，则 $y \in \mathcal{F}$。 |
| U009 | `univ_mem'` | theorem | 113 | 设 $s$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若对每个 $a \in \alpha$ 都有 $a \in s$（即 $s$ 是全集），则 $s \in \mathcal{F}$。 |
| U010 | `inter_mem` | theorem | 116 | 设 $s, t$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s \in \mathcal{F}$ 且 $t \in \mathcal{F}$，则 $s \cap t \in \mathcal{F}$。 |
| U011 | `mp_mem` | theorem | 119 | 设 $s, t$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。若 $s \in \mathcal{F}$ 且集合 $\{x \mid x \in s \to x \in t\}$ 属于 $\mathcal{F}$，则 $t \in \mathcal{F}$。 |
| U012 | `copy` | def | 123 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$S$ 为 $\alpha$ 的子集族，且对每个子集 $s$ 有 $s \in S \iff s \in \mathcal{F}$。则由这些数据可构造 $\alpha$ 上的滤子 $\mathrm{copy}(\mathcal{F}, S)$，其底层集合族恰为 $S$：含全集、向上封闭、二元交封闭三条证明都由等价关系从 $\mathcal{F}$ 的相应公理搬运得到。 |
| U013 | `mem_copy` | theorem | 129 | 设 $\mathcal{F}$ 为滤子，$S$ 为子集族，$h$ 是 $S$ 与 $\mathcal{F}$ 的集合族逐点等价的证明。则对子集 $s$，$s \in \mathrm{copy}(\mathcal{F}, S, h)$ 当且仅当 $s \in S$。 |
| U014 | `comk` | def | 134 | 设 $p$ 是 $\alpha$ 的子集上的性质，且满足：$p(\emptyset)$；向下封闭（若 $p(t)$ 且 $s \subseteq t$，则 $p(s)$）；二元并封闭（若 $p(s)$ 且 $p(t)$，则 $p(s \cup t)$）。则存在 $\alpha$ 上的滤子 $\mathrm{comk}(p)$，其集合族为 $\{s \mid p(s^{\mathrm{c}})\}$：子集 $s$ 属于该滤子当且仅当 $s$ 的补集满足 $p$。 |
| U015 | `mem_comk` | lemma | 142 | 设 $p$ 与三条假设如滤子构造 comk 所要求。则对任意子集 $s$，$s \in \mathrm{comk}(p)$ 当且仅当 $p(s^{\mathrm{c}})$。 |
| U016 | `principal` | def | 147 | 设 $s$ 为 $\alpha$ 的子集。$s$ 的主滤子 $\mathrm{principal}(s)$（记作 $\mathcal{P}_s$）以 $s$ 的所有超集为集合族：子集 $t$ 属于 $\mathcal{P}_s$ 当且仅当 $s \subseteq t$。 |
| U017 | `mem_principal` | theorem | 156 | 设 $s, t$ 为 $\alpha$ 的子集。则 $s \in \mathcal{P}_t$ 当且仅当 $t \subseteq s$。 |
| U018 | `instPure` | instance | 160 | $\alpha$ 上的滤子族带有纯运算：对 $x \in \alpha$，$\mathrm{pure}(x)$ 是以所有含 $x$ 的子集为集合族的滤子，即对子集 $s$ 有 $s \in \mathrm{pure}(x) \iff x \in s$。它由主滤子 $\mathcal{P}_{\{x\}}$ 的集合族等价改写成 $\{s \mid x \in s\}$ 得到。 |
| U019 | `mem_pure` | theorem | 164 | 对 $a \in \alpha$ 与子集 $s$，$s \in \mathrm{pure}(a)$ 当且仅当 $a \in s$。 |
| U020 | `ker` | def | 168 | 滤子 $\mathcal{F}$ 的核定义为它所有集合的交：$\ker \mathcal{F} = \bigcap_{s \in \mathcal{F}} s$，即 $\bigcap \mathcal{F}.sets$。 |
| U021 | `join` | def | 171 | 设 $\mathcal{J}$ 是 $\alpha$ 上滤子的滤子（即 $\mathcal{J}$ 是滤子空间 $\mathrm{Filter}(\alpha)$ 上的滤子）。并 $\mathrm{join}(\mathcal{J})$ 是 $\alpha$ 上的滤子，其集合族为 $\{s \mid \{t \mid s \in t\} \in \mathcal{J}\}$：$s$ 属于并当且仅当“含 $s$ 的滤子全体”属于 $\mathcal{J}$。 |
| U022 | `mem_join` | theorem | 178 | 设 $s$ 为 $\alpha$ 的子集，$\mathcal{J}$ 为滤子空间上的滤子。则 $s \in \mathrm{join}(\mathcal{J})$ 当且仅当 $\{t \mid s \in t\} \in \mathcal{J}$。 |
| U023 | `instPartialOrder` | instance | 181 | $\alpha$ 上的滤子族带有偏序 $\le$，定义为：$\mathcal{F} \le \mathcal{G}$ 当且仅当 $\mathcal{G}$ 的每个集合都属于 $\mathcal{F}$（即集合族方向的反包含 $\mathcal{G}.sets \subseteq \mathcal{F}.sets$）。此关系自反、传递且反对称。 |
| U024 | `le_def` | theorem | 187 | 对滤子 $\mathcal{F}, \mathcal{G}$，$\mathcal{F} \le \mathcal{G}$ 当且仅当对每个子集 $x$，$x \in \mathcal{G}$ 蕴含 $x \in \mathcal{F}$。 |
| U025 | `instSupSet` | instance | 190 | 设 $S$ 为 $\alpha$ 上滤子的集合（滤子族）。$S$ 的上确界 $\bigvee S$ 定义为 $\mathrm{join}(\mathcal{P}_S)$，其中 $\mathcal{P}_S$ 是以 $S$ 为主集合、在滤子空间上的主滤子。 |
| U026 | `mem_sSup` | theorem | 193 | 设 $s$ 为子集，$S$ 为 $\alpha$ 上滤子的集合。则 $s \in \bigvee S$ 当且仅当对每个 $\mathcal{F} \in S$ 有 $s \in \mathcal{F}$。 |
| U027 | `sInf` | def | 199 | 设 $s$ 为 $\alpha$ 上滤子的集合。其下确界 $\bigwedge s$ 定义为所有下界组成的滤子族的上确界：$\bigwedge s = \bigvee \{\mathcal{F} \mid \forall \mathcal{G} \in s,\ \mathcal{F} \le \mathcal{G}\}$。该定义被标记为不可约，以免在类型合一过程中被展开。 |
| U028 | `instInfSet` | instance | 201 | $\alpha$ 上的滤子族带有任意交运算：对滤子族 $s$，$\bigwedge s$ 由上述下界构造定义（先取 $s$ 的所有下界，再取上确界）。 |
| U029 | `sSup_lowerBounds` | theorem | 204 | 设 $s$ 为 $\alpha$ 上滤子的集合，$\mathrm{lowerBounds}(s)$ 表示 $s$ 的所有下界之集。则 $\bigvee \mathrm{lowerBounds}(s) = \bigwedge s$。 |
| U030 | `instTop` | instance | 207 | $\alpha$ 上的滤子族有最大元 $\top$：对子集 $s$，$s \in \top$ 当且仅当 $s$ 含每个元素（即 $s = \alpha$）。构造上，$\top$ 是 $\bigvee \{\mathrm{pure}(x) \mid x \in \alpha\}$ 的集合族的等价改写：由任意并的成员判据，$s \in \bigvee\{\mathrm{pure}(x)\} \iff \forall x,\ x \in s$。 |
| U031 | `mem_top_iff_forall` | theorem | 210 | 对子集 $s$，$s \in \top$ 当且仅当对每个 $x \in \alpha$ 有 $x \in s$。 |
| U032 | `mem_top` | theorem | 214 | 对子集 $s$，$s \in \top$ 当且仅当 $s = \alpha$。 |
| U033 | `instBot` | instance | 217 | $\alpha$ 上的滤子族有最小元 $\bot$：每个子集都属于 $\bot$，即其集合族为全体子集。构造上，$\bot$ 是空族的上确界 $\bigvee \emptyset$ 的集合族（它同样是全体子集）的等价改写。 |
| U034 | `mem_bot` | theorem | 221 | 对每个子集 $s$，$s \in \bot$。 |
| U035 | `instInf` | instance | 226 | 设 $\mathcal{F}, \mathcal{G}$ 为 $\alpha$ 上的滤子。其交 $\mathcal{F} \sqcap \mathcal{G}$ 是 $\alpha$ 上的滤子，集合族为 $\{s \mid \exists a \in \mathcal{F},\ \exists b \in \mathcal{G},\ s = a \cap b\}$：$s$ 属于交滤子当且仅当 $s$ 是某个 $\mathcal{F}$-集合与某个 $\mathcal{G}$-集合的交。 |
| U036 | `instSup` | instance | 241 | 设 $\mathcal{F}, \mathcal{G}$ 为 $\alpha$ 上的滤子。其并 $\mathcal{F} \sqcup \mathcal{G}$ 是 $\alpha$ 上的滤子，集合族为 $\{s \mid s \in \mathcal{F} \wedge s \in \mathcal{G}\}$：$s$ 属于并滤子当且仅当 $s$ 同时属于 $\mathcal{F}$ 与 $\mathcal{G}$。构造上它是 $\bigvee\{\mathcal{F}, \mathcal{G}\}$ 的集合族的等价改写。 |
| U037 | `instSDiff` | instance | 246 | 设 $\mathcal{F}, \mathcal{G}$ 为 $\alpha$ 上的滤子。相对补 $\mathcal{F} \setminus \mathcal{G}$ 是 $\alpha$ 上的滤子，集合族为 $\{s \mid \forall t \in \mathcal{G},\ s \subseteq t \to t \in \mathcal{F}\}$：$s$ 属于 $\mathcal{F} \setminus \mathcal{G}$ 当且仅当对 $\mathcal{G}$ 的每个集合 $t$，只要 $s \subseteq t$ 就有 $t \in \mathcal{F}$。 |
| U038 | `instHNot` | instance | 259 | 对 $\alpha$ 上的滤子 $\mathcal{F}$，其 Heyting 否定（余 Heyting 否定）定义为 $\neg \mathcal{F} = \mathcal{P}_{(\ker \mathcal{F})^{\mathrm{c}}}$：以核的补集为主集合的主滤子。 |
| U039 | `mem_sdiff` | theorem | 262 | 对滤子 $\mathcal{F}, \mathcal{G}$ 与子集 $s$，$s \in \mathcal{F} \setminus \mathcal{G}$ 当且仅当对每个 $t \in \mathcal{G}$，若 $s \subseteq t$ 则 $t \in \mathcal{F}$。 |
| U040 | `hnot_def` | theorem | 264 | 对滤子 $\mathcal{F}$，$\neg \mathcal{F} = \mathcal{P}_{(\ker \mathcal{F})^{\mathrm{c}}}$。 |
| U041 | `NeBot` | class | 270 | 对 $\alpha$ 上的滤子 $\mathcal{F}$，命题 $\mathrm{NeBot}(\mathcal{F})$ 说 $\mathcal{F}$ 是非平凡滤子，定义为 $\mathcal{F} \ne \bot$。它是一个类，由一个字段组成：$\mathcal{F} \ne \bot$（等价地，空集不属于 $\mathcal{F}$）。 |
| U042 | `neBot_iff` | theorem | 275 | 对 $\alpha$ 上的滤子 $\mathcal{F}$，$\mathrm{NeBot}(\mathcal{F})$ 当且仅当 $\mathcal{F} \ne \bot$。 |
| U043 | `Eventually` | def | 280 | 设 $p$ 是 $\alpha$ 上的谓词，$\mathcal{F}$ 是 $\alpha$ 上的滤子。命题“$p$ 沿 $\mathcal{F}$ 最终成立”，记作 $\forall^{\mathcal{F}} x,\ p(x)$，定义为集合 $\{x \mid p(x)\}$ 属于 $\mathcal{F}$：$\forall^{\mathcal{F}} x,\ p(x) \iff \{x \mid p(x)\} \in \mathcal{F}$。 |
| U044 | `Frequently` | def | 288 | 设 $p$ 是 $\alpha$ 上的谓词，$\mathcal{F}$ 是 $\alpha$ 上的滤子。命题“$p$ 沿 $\mathcal{F}$ 频繁成立”，记作 $\exists^{\mathcal{F}} x,\ p(x)$，定义为并非最终所有点都不满足 $p$：$\exists^{\mathcal{F}} x,\ p(x) \iff \neg\,\forall^{\mathcal{F}} x,\ \neg p(x)$；等价地，$\{x \mid \neg p(x)\} \notin \mathcal{F}$。 |
| U045 | `EventuallyEq` | def | 296 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$ 为函数。称 $f$ 与 $g$ 沿 $\mathcal{F}$ 最终相等，记作 $f =^{\mathcal{F}} g$，定义为集合 $\{x \mid f(x) = g(x)\}$ 属于 $\mathcal{F}$，即 $\forall^{\mathcal{F}} x,\ f(x) = g(x)$。 |
| U046 | `EventuallyLE` | def | 301 | 设 $\beta$ 带有二元关系 $\le$，$\mathcal{F}$ 为 $\alpha$ 上的滤子，$f, g : \alpha \to \beta$。称 $f$ 沿 $\mathcal{F}$ 最终不超过 $g$，记作 $f \le^{\mathcal{F}} g$，定义为 $\{x \mid f(x) \le g(x)\} \in \mathcal{F}$，即 $\forall^{\mathcal{F}} x,\ f(x) \le g(x)$。 |
| U047 | `EventuallyEqSet` | def | 309 | 设 $s, t$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。称 $s$ 与 $t$ 沿 $\mathcal{F}$ 最终相等，定义为集合 $\{x \mid (x \in s \leftrightarrow x \in t)\}$ 属于 $\mathcal{F}$；即把示性谓词 $x \mapsto x \in s$ 与 $x \mapsto x \in t$ 视为函数后的最终相等。 |
| U048 | `EventuallySubset` | def | 317 | 设 $s, t$ 为 $\alpha$ 的子集，$\mathcal{F}$ 为 $\alpha$ 上的滤子。称 $s$ 沿 $\mathcal{F}$ 最终包含于 $t$，定义为集合 $\{x \mid x \in s \to x \in t\}$ 属于 $\mathcal{F}$；即示性谓词 $x \mapsto x \in s$ 沿 $\mathcal{F}$ 最终不超过 $x \mapsto x \in t$（命题之间的序取蕴含）。 |
| U049 | `map` | def | 412 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$m : \alpha \to \beta$。$\mathcal{F}$ 沿 $m$ 的前推（像滤子）$m_*\mathcal{F}$ 是 $\beta$ 上的滤子，其集合族为 $\{s \mid m^{-1}(s) \in \mathcal{F}\}$：$\beta$ 的子集 $s$ 属于前推滤子当且仅当 $m^{-1}(s)$ 属于 $\mathcal{F}$。 |
| U050 | `Tendsto` | def | 421 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$\mathcal{G}$ 为 $\beta$ 上的滤子，$f : \alpha \to \beta$。命题 $\mathrm{Tendsto}(f, \mathcal{F}, \mathcal{G})$（$f$ 沿 $\mathcal{F}$ 收敛到 $\mathcal{G}$）定义为前推滤子满足 $f_*\mathcal{F} \le \mathcal{G}$；按偏序的展开，这等价于：对每个 $t \in \mathcal{G}$ 有 $f^{-1}(t) \in \mathcal{F}$。 |
| U051 | `comap` | def | 432 | 设 $m : \alpha \to \beta$，$\mathcal{G}$ 为 $\beta$ 上的滤子。拉回 $m^*\mathcal{G}$ 是 $\alpha$ 上的滤子，其集合族为 $\{s \mid \exists t \in \mathcal{G},\ m^{-1}(t) \subseteq s\}$：$s$ 属于拉回滤子当且仅当存在 $\mathcal{G}$ 中的集合 $t$，使 $m^{-1}(t) \subseteq s$。 |
| U052 | `coprod` | def | 440 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$\mathcal{G}$ 为 $\beta$ 上的滤子。余积 $\mathcal{F} \oplus \mathcal{G}$ 是 $\alpha \times \beta$ 上的滤子，定义为两个坐标投影拉回的上确界：$\mathcal{F} \oplus \mathcal{G} = (\pi_1^*\mathcal{F}) \vee (\pi_2^*\mathcal{G})$，其中 $\pi_1 : \alpha \times \beta \to \alpha$ 与 $\pi_2 : \alpha \times \beta \to \beta$ 为坐标投影。 |
| U053 | `instSProd` | instance | 445 | 对 $\alpha$ 上的滤子 $\mathcal{F}$ 与 $\beta$ 上的滤子 $\mathcal{G}$，积滤子 $\mathcal{F} \times \mathcal{G}$ 是 $\alpha \times \beta$ 上的滤子，定义为两个坐标投影拉回的交：$\mathcal{F} \times \mathcal{G} = (\pi_1^*\mathcal{F}) \sqcap (\pi_2^*\mathcal{G})$。 |
| U054 | `prod_eq_inf` | theorem | 448 | 对 $\alpha$ 上的滤子 $\mathcal{F}$ 与 $\beta$ 上的滤子 $\mathcal{G}$，有 $\mathcal{F} \times \mathcal{G} = (\pi_1^*\mathcal{F}) \sqcap (\pi_2^*\mathcal{G})$。 |
| U055 | `pi` | def | 452 | 设 $\iota$ 为指标类型，$(\alpha_i)_{i \in \iota}$ 为一族类型，$(f_i)_{i \in \iota}$ 为每个 $i$ 上 $\alpha_i$ 的滤子。积滤子 $\prod_i f_i$ 是 $\prod_i \alpha_i$ 上的滤子，定义为 $\bigwedge_i \pi_i^*(f_i)$，其中 $\pi_i : \prod_j \alpha_j \to \alpha_i$ 为第 $i$ 个坐标投影，$\pi_i^*(f_i)$ 为其拉回。 |
| U056 | `bind` | def | 459 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$m : \alpha \to \mathrm{Filter}(\beta)$ 把每个 $a \in \alpha$ 送到 $\beta$ 上的滤子 $m(a)$。绑定 $\mathcal{F} \gg m$ 定义为 $\mathrm{join}(m_*\mathcal{F})$：先沿 $m$ 把 $\mathcal{F}$ 前推为滤子的滤子，再取并。 |
| U057 | `seq` | def | 463 | 设 $\mathcal{F}$ 为 $\alpha \to \beta$ 型函数上的滤子，$\mathcal{G}$ 为 $\alpha$ 上的滤子。应用序列 $\mathcal{F} \star \mathcal{G}$ 是 $\beta$ 上的滤子，其集合族为 $\{s \mid \exists u \in \mathcal{F},\ \exists t \in \mathcal{G},\ \forall m \in u,\ \forall x \in t,\ m(x) \in s\}$。 |
| U058 | `curry` | def | 476 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$\mathcal{G}$ 为 $\beta$ 上的滤子。滤子 $\mathrm{curry}(\mathcal{F}, \mathcal{G})$ 定义在 $\alpha \times \beta$ 上：$\mathrm{curry}(\mathcal{F}, \mathcal{G}) = \mathrm{bind}(\mathcal{F},\ a \mapsto (b \mapsto (a, b))_*\mathcal{G})$，即对 $\mathcal{F}$ 作绑定，每个 $a$ 处把 $\mathcal{G}$ 沿 $b \mapsto (a, b)$ 前推。 |
| U059 | `instBind` | instance | 479 | 滤子族带有绑定实例：$\mathcal{F} \gg m$ 就是上述定义 $\mathrm{join}(m_*\mathcal{F})$。 |
| U060 | `instFunctor` | instance | 482 | 滤子族带有函子实例：函子映射由前推给出，即 $m \mapsto (\mathcal{F} \mapsto m_*\mathcal{F})$。 |
| U061 | `lift` | def | 486 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$g$ 把每个 $\alpha$ 的子集送到 $\beta$ 上的滤子。提升 $\mathrm{lift}(\mathcal{F}, g)$ 是 $\beta$ 上的滤子，定义为 $\bigwedge_{s \in \mathcal{F}} g(s)$：对 $\mathcal{F}$ 中的集合 $s$ 取下确界。 |
| U062 | `lift'` | def | 491 | 设 $\mathcal{F}$ 为 $\alpha$ 上的滤子，$h$ 把 $\alpha$ 的子集送到 $\beta$ 的子集。提升 $\mathrm{lift}'(\mathcal{F}, h)$ 定义为 $\mathrm{lift}(\mathcal{F}, \mathcal{P} \circ h)$：对每个 $s \in \mathcal{F}$ 取主滤子 $\mathcal{P}_{h(s)}$，再对 $s \in \mathcal{F}$ 取下确界。它可看作前推的推广。 |
| U063 | `IsBounded` | def | 497 | 设 $r$ 为 $\alpha$ 上的二元关系，$\mathcal{F}$ 为 $\alpha$ 上的滤子。称 $\mathcal{F}$ 关于 $r$ 最终有界，记作 $\mathrm{IsBounded}(r, \mathcal{F})$，若存在 $b \in \alpha$ 使 $r(x, b)$ 对 $\mathcal{F}$-最终的所有 $x$ 成立：$\exists b,\ \forall^{\mathcal{F}} x,\ r(x, b)$。 |
| U064 | `IsBoundedUnder` | def | 502 | 设 $r$ 为 $\alpha$ 上的二元关系，$\mathcal{F}$ 为 $\beta$ 上的滤子，$u : \beta \to \alpha$。称 $u$ 沿 $\mathcal{F}$ 关于 $r$ 最终有界，记作 $\mathrm{IsBoundedUnder}(r, \mathcal{F}, u)$，若 $u_*\mathcal{F}$ 关于 $r$ 最终有界；按定义展开即 $\exists b \in \alpha,\ \forall^{\mathcal{F}} x,\ r(u(x), b)$。 |
| U065 | `IsCobounded` | def | 515 | 设 $r$ 为 $\alpha$ 上的二元关系，$\mathcal{F}$ 为 $\alpha$ 上的滤子。称 $\mathcal{F}$ 关于 $r$ 余有界（亦称频繁有界），记作 $\mathrm{IsCobounded}(r, \mathcal{F})$，若存在 $b \in \alpha$，使得对每个 $a \in \alpha$：若 $r(x, a)$ 对 $\mathcal{F}$-最终的所有 $x$ 成立，则 $r(b, a)$ 成立。即 $\exists b,\ \forall a,\ (\forall^{\mathcal{F}} x,\ r(x, a)) \to r(b, a)$。 |
| U066 | `IsCoboundedUnder` | def | 521 | 设 $r$ 为 $\alpha$ 上的二元关系，$\mathcal{F}$ 为 $\beta$ 上的滤子，$u : \beta \to \alpha$。称 $u$ 沿 $\mathcal{F}$ 关于 $r$ 余有界，记作 $\mathrm{IsCoboundedUnder}(r, \mathcal{F}, u)$，若 $u_*\mathcal{F}$ 关于 $r$ 余有界，即 $\exists b \in \alpha,\ \forall a,\ (\forall^{\mathcal{F}} x,\ r(u(x), a)) \to r(b, a)$。 |