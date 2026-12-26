# 体积审计

在 2026-12-26 的开发环境量得：

| 组件 | 大小 | 是否随 release |
|---|---:|---|
| Lean toolchain `leanprover--lean4---v4.35.0` | 3,261.8 MB | 否 |
| Mathlib `.lake/packages/mathlib` | 6,927.4 MB | 否 |
| 整个 `D:\lean\munkres_lean` | 7,376.3 MB | 否（含 Mathlib） |
| 插件 `dsh-echo` | 1.4 MB | 是 |
| Python `echo/` + `tools/` | 1.1 MB | 是 |
| 15 个 beta pack 过滤后的 reader/fact 内容 | 55.6 MB | 是 |
| `.tmp-katex` | 5.2 MB | 是 |
| 本 release 总量 | 约 60 MB | 是 |

Lean + Mathlib 合计约 **10.2 GB**，不适合作为 GitHub 普通仓库内容分发，因此 release 只保留：

- Lean：<https://github.com/leanprover/lean4/releases/tag/v4.35.0>
- elan：<https://github.com/leanprover/elan>
- Mathlib：<https://github.com/leanprover-community/mathlib4>（v4.35.0 / `56a00585`）

安装后运行 `bootstrap-lean.ps1` 把 pack manifest 的路径改到本地 Lean/Mathlib。

说明：本 release 包含 15 个 beta pack（含 MeasureTheory 与 Filter 测试内容）；打包脚本 `package_beta_reader.py` 的旧版 zip 只包含三份 MeasureTheory pack，最终 GitHub release 以本目录为准。
