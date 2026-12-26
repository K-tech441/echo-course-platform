# Echo Course Platform — Release

Echo 是一个把 Mathlib 的 module 转成可读课程/讲义并接入 DSH 的学习平台：

```text
Mathlib module
  → beta pack（units.json + local Lean）
  → course → module → unit
  → reader（preview / lesson / Echo lecture）
```

本目录是 GitHub 发布用的完整交付版，已经包含 reader、插件、Python 工具、课程数据、KaTeX、当前 beta packs 与安装脚本。

## 先看

- [INSTALL.md](INSTALL.md)：新用户安装与 DSH 初始化步骤
- [DSH_INIT_PROMPT.md](DSH_INIT_PROMPT.md)：把初始化交给 DSH agent 时可以粘贴的提示词
- [SIZE.md](SIZE.md)：依赖体积审计与为什么不打包 Lean/Mathlib
- [content/docs/reader-system-framework.md](content/docs/reader-system-framework.md)：课程/读者系统框架
- [content/docs/course-session-architecture.md](content/docs/course-session-architecture.md)：一课一 session、course-lead preset
- [content/docs/beta-cli.md](content/docs/beta-cli.md)：beta pack 工具链

## 目录

```text
plugin/                 DSH Echo 插件（UI、API、prompt contract、course-lead preset）
content/
  echo/                 Python 包（DSH bridge、course、lecture renderer）
  tools/                beta_pipeline / beta_to_echo / beta_catalog / set_lean_paths
  packs/validation/     beta packs（含 reader 产物与 fact source）
  courses/              课程记录（measure-theory / filter-theory / topology）
  docs/                 当前框架和依赖文档
  .tmp-katex/           本地 KaTeX 资源
install.ps1             Windows 自动安装入口
install.py              install.ps1 调用的 profile/插件安装器
bootstrap-lean.ps1      配置 Lean / Mathlib 本地路径
```

## 体积

本 release 不包含 Lean 和 Mathlib：

- Lean 工具链约 **3.26 GB**；
- Mathlib 约 **6.93 GB**；
- 合计约 **10.2 GB**，超过正常 GitHub 仓库发布限制。

完整说明与官方链接见 [SIZE.md](SIZE.md)。reader、插件、工具、课程和当前 beta packs 已随包提供（约 60 MB）。

## 最短安装路径

1. 安装 DSH Desktop（建议 `0.3.0-rc.2` 或更高兼容版本）。
2. 解压本 release，进入本目录。
3. 在 PowerShell 中运行：
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\install.ps1
   ```
4. 重启 DSH Desktop 或开关一次 Echo 插件。
5. 打开：
   ```text
   http://127.0.0.1:<当前 GUI 端口>/plugins/echo/
   ```
   或点击左侧栏的 **Echo 平台**。

安装脚本会：

- 修改 `plugin/cordis.patch.yml` 的 `repo` 指向本目录 `content/`；
- 设置 Python 路径；
- 把 `@local/dsh-echo` 注册进 DSH profile；
- 建立 profile `node_modules` 的 junction 到 release `plugin/`。

## 课程使用

- 课程页：`/plugins/echo/`
- module 页：`/plugins/echo/module.html?course=...&module=...`
- 单元阅读：`/plugins/echo/lesson.html?source=beta&course=...&pack=...&unit=...`
- 语义讲义：`/plugins/echo/beta/<pack>/echo/lecture.html?course=...`

课程页的“想学点什么？”会新建一个 DSH 会话，使用 `course-lead` preset 进行课程 intake。课程会话通过 `courses/<id>.json` 的 `session_id` 绑定；阅读页的框选提问会路由到对应课程会话。

## Lean / Mathlib

Lean 和 Mathlib 需要按官方渠道单独安装（版本基准：Lean `v4.35.0`、Mathlib `v4.35.0` / `56a00585`）。安装后运行：

```powershell
.\bootstrap-lean.ps1 -LeanProject <你的 Lean 工程> -Mathlib <mathlib 目录>
```

它会把所有 beta pack manifest 的 `source` / `lean_project` / `lake` 更新到你的本地路径，并提示设置：

```text
ECHO_MATHLIB
ECHO_LEAN_PROJECT
```

## 已知限制

- lean/mathlib 不在包内；
- 旧的 `filter-theory` 课程记录 `session_id` 已在 release 中清空，新的课程会话需要重新创建；
- DSH 安装存在 profile 路径差异时，请用 `install.ps1 -Profile <path>`；
- 修改插件后需要重启 DSH 或开关一次插件。
