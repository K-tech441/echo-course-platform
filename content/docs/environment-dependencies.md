# 环境与依赖审计

本文件记录当前 Echo beta / 课程平台工作区的上下游依赖。路径是本机审计时的实际路径；换机器时需要按表格替换。

## 1. 上游 runtime

### DSH Desktop

```text
版本       0.3.0-rc.2
安装目录   D:\dsh\resources\app
主包       D:\dsh\resources\app.asar
profile    C:\Users\Lenovo\.dsh\profiles\desktop
bundles    @deepseek-ai/dsh-base
           @deepseek-ai/dsh-web-app
           @deepseek-ai/dsh-desktop-host
           @local/dsh-echo
           dsh-purge-community（同时安装，但不是 Echo 依赖）
```

Echo 使用的是 DSH 宿主提供的插件/服务契约，不是单独运行的 Node 服务。

插件依赖：

```text
index.js Host inject:
  tools
  systemPrompt
  webServer

client.js Client inject:
  sidebarRight
  sidebarRightTabs
  slots
  layout
  sessions
  uiWorkspace

course-lead preset:
  @deepseek-ai/dsh-persona
  @deepseek-ai/dsh-agent-preset-registry（由 DSH runtime 提供 registry）
  @deepseek-ai/dsh-tool-* / dsh-skill-filesystem
```

`course-lead` 由 `dsh-echo/lib/course-preset.cjs` 通过 `agentPresets.register()` 注册；它不是对 `dsh-purge-community` 的修改。当前 profile 的 `selectedDefault` 是 `unrestricted`，但显式 `agentPreset: 'course-lead'` 优先。

### Python

```text
解释器   C:\Users\Lenovo\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe
版本     3.12.14
```

`echo/`、`tools/` 当前只依赖 Python 标准库。仓库没有 `requirements.txt` / `pyproject.toml`；若迁移环境，确认解释器路径并在 `dsh-echo/cordis.patch.yml` 的 `python` 配置中同步。

### Lean / Lake / Mathlib

```text
lean-toolchain   leanprover/lean4:v4.35.0
lake             D:\lean\elan\bin\lake.exe
lake version     Lake 5.0.0-src+eb6cafb (Lean 4.35.0)
mathlib          D:\lean\munkres_lean\.lake\packages\mathlib
mathlib git      v4.35.0 / 56a00585
```

用于：

- `beta_pipeline.py` 的 `compile`、`check-types`、`check-types-names`；
- `scaffold` 读取 Lean environment 和 declaration ranges；
- `check-types` 临时 Lake 项目的 `path` 依赖。

### KaTeX

```text
本地包     .tmp-katex/package
版本       0.16.11
browser    dist/katex.min.css / katex.min.js / contrib/auto-render.min.js
插件 vendor viewer/vendor/katex（同样本地提供）
```

`echo/lecture_html.py` 与 `beta_pipeline.py preview` 会复制本地资源；不依赖 CDN。当前 KaTeX `auto-render.js` 是 ESM，浏览器必须用 UMD 的 `auto-render.min.js`。

### 数据依赖

```text
packs/validation/<pack>/manifest.json
packs/validation/<pack>/units.json
packs/validation/<pack>/proof_loop/lean/*.lean
packs/validation/<pack>/echo/base.json / teach.json / lecture.html
packs/validation/<pack>/preview.html
packs/validation/<pack>/assets/katex
packs/validation/catalog.json
packs/validation/module_roadmap.json
courses/index.json
courses/<id>.json
```

`manifest.json` 中 `source`、`lean_project`、`lake` 为绝对路径；`source_import` 是 Lean 模块名。当前所有 beta pack 的 `lean_project` 都指向 `D:\lean\munkres_lean`。

## 2. 内部工具链（下游生成）

```text
tools/beta_pipeline.py
  coverage / scaffold / lint / compile / check-types / check-types-names
  inventory / outline / render / preview / audit

tools/beta_to_echo.py
  units.json → echo/base.json + teach.json + lecture.json + lecture.html + katex

tools/beta_catalog.py
  packs/validation/beta-* → catalog.json / catalog.md / module_roadmap.json

tools/package_beta_reader.py
  plugin + 3 beta packs + courses + tools + docs → dist/beta-reader.zip
```

## 3. 下游消费者

### DSH Echo 插件

```text
@local/dsh-echo → D:\deepseek工作区\dsh-bundles\dsh-echo
profile link    → C:\Users\Lenovo\.dsh\profiles\desktop\node_modules\@local\dsh-echo
```

Web 路由：

```text
/plugins/echo/                         course.html
/plugins/echo/module.html             module.html
/plugins/echo/lesson.html             unit 单卡阅读
/plugins/echo/beta.html               全部 module/catalog
/plugins/echo/beta/<pack>/preview.html
/plugins/echo/beta/<pack>/echo/lecture.html
/plugins/echo/beta/<pack>/...          JSON / assets / units.md
/plugins/echo/api/beta/catalog
/plugins/echo/api/courses
/plugins/echo/api/course?course=...
/plugins/echo/api/show
/plugins/echo/api/answer?course=...
```

插件读取 `config.repo`（当前 `D:/AI4math teaching`）里的 `packs/validation` 与 `courses`。`packs/.echo-show.json` 是展示状态；回答按课程写 `packs/.echo-answers/<course>.json`。

### 课程数据

```text
courses/measure-theory.json
courses/filter-theory.json   ← 当前 session_id=session-26de...，仍记录为 unrestricted
courses/topology.json
```

`session_id` 用于把选区提问路由到课程主会话；DSH 不允许已开始会话中途切换 preset。旧的 `filter-theory` 会话需另行新建 course session 并更新绑定。

## 4. 已知环境边界

- Windows/PowerShell 审计环境；`check-types` 临时项目的 `.lake/packages` 链接是 Windows junction（代码有非 Windows symlink 分支）。
- 插件修改后需要重启 DSH 或开关一次插件。
- `course-lead` preset 在 Echo 插件启动时异步注册；若 registry 尚未就绪，client 的 `sessions.create` 会回退默认 preset 并打印 warning。
- 当前 profile 同时安装 `dsh-purge-community`，但其 `unrestricted` 不是 Echo 的依赖；不要以为改了 Echo 的 preset 就等于改了 Purge。
- 当前 Web 入口只有课程平台路由；历史 Web 面板不再属于运行路径。
- 最终分发封装只包含三份 beta pack（Dirac.Def、OuterMeasure、Trim）、`courses`、插件和工具；其他 beta-filter packs 留在工作区用于测试，不会进入当前 zip。
