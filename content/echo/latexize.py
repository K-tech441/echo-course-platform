"""Unicode math → LaTeX math spans for base.json.

只包装“含数学算子的非中文片段”，避免把中文词包进 $...$。
"""

from __future__ import annotations

import re

CJK = re.compile(r"[\u4e00-\u9fff]+")
MATH = set("∀∃∫∑⨆⨅→↦≤≥≠∈⊆∪∩·⟹↔∞∂ℝℕαβγδεζηθικλμνξοπρστυφχψωΓΔΘΛΞΠΣΦΨΩ")

COMBINED = [
    ("ℝ≥0∞", r"\mathbb{R}_{\ge 0}^{\infty}"),
    ("ℝ≥0", r"\mathbb{R}_{\ge 0}"),
    ("∫⁻", r"\int^-"),
    ("⁻¹", r"^{-1}"),
]

SYM = {
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta",
    "ε": r"\varepsilon", "ζ": r"\zeta", "η": r"\eta", "θ": r"\theta",
    "ι": r"\iota", "κ": r"\kappa", "λ": r"\lambda", "μ": r"\mu",
    "ν": r"\nu", "ξ": r"\xi", "π": r"\pi", "ρ": r"\rho",
    "σ": r"\sigma", "τ": r"\tau", "φ": r"\varphi", "χ": r"\chi",
    "ψ": r"\psi", "ω": r"\omega",
    "Γ": r"\Gamma", "Δ": r"\Delta", "Θ": r"\Theta", "Λ": r"\Lambda",
    "Ξ": r"\Xi", "Π": r"\Pi", "Σ": r"\Sigma", "Φ": r"\Phi", "Ψ": r"\Psi", "Ω": r"\Omega",
    "ℝ": r"\mathbb{R}", "ℕ": r"\mathbb{N}", "ℤ": r"\mathbb{Z}", "ℚ": r"\mathbb{Q}", "ℂ": r"\mathbb{C}",
    "∀": r"\forall", "∃": r"\exists", "→": r"\to", "↦": r"\mapsto",
    "≤": r"\le", "≥": r"\ge", "≠": r"\ne", "∞": r"\infty",
    "∂": r"\partial", "∑": r"\sum", "∫": r"\int", "⨆": r"\bigsqcup", "⨅": r"\bigwedge",
    "∈": r"\in", "⊆": r"\subseteq", "⊂": r"\subset", "∪": r"\cup", "∩": r"\cap",
    "·": r"\cdot", "⟹": r"\Longrightarrow", "⟸": r"\Longleftarrow",
    "↔": r"\leftrightarrow", "⁻": r"^{-}", "₀": r"_{0}", "₁": r"_{1}", "₂": r"_{2}",
    "′": r"'", "−": "-",
}


def _math(s: str) -> str:
    s = s.replace("liminf", r"\liminf").replace("spt", r"\operatorname{spt}")
    s = s.replace("∣", r"\mid").replace("*", r"\cdot ")
    for a, b in COMBINED:
        s = s.replace(a, b)
    for a, b in SYM.items():
        s = s.replace(a, b)
    return s


def latexize(s: str) -> str:
    """只转换“纯数学字符串”：无中文、含算子、括号平衡。

    混合中文/公式的 prose 保持原样，避免把中文标点包进 $...$。
    """
    if not s or "$" in s:
        return s
    if re.search(r"[\u4e00-\u9fff]", s):
        return s
    if any(ch in s for ch in "，。；：、（）【】「」"):
        return s
    ops = "∀∃∫∑⨆⨅→↦≤≥≠∈⊆∪∩⟹↔∞∂"
    if not any(ch in s for ch in ops):
        return s
    if s.count("{") != s.count("}"):
        return s
    return "$" + _math(s).strip() + "$"


def walk(obj):
    if isinstance(obj, str):
        return latexize(obj)
    if isinstance(obj, list):
        return [walk(x) for x in obj]
    if isinstance(obj, dict):
        return {k: walk(v) for k, v in obj.items()}
    return obj
