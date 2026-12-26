# @local/dsh-echo

DSH 插件：把 **Echo 反向教学**（mathlib → 讲义）做进 DSH。

- 后端 11 个工具：`echo_status` / `echo_plan` / `echo_next` / `echo_show` / `echo_brief` /
  `echo_spec` / `echo_gate` / `echo_frontier` / `echo_coverage` / `echo_render` / `echo_gen`；
- 系统提示注入：area → 模块 → frontier → 讲义 的流程契约（每轮常驻，order=860）；
- **对话页入口（client 半）**：
  - **agent 自主展示**：agent 调 `echo_show(pack, unit)` → 客户端轮询 `/api/show` →
    自动打开右侧栏**全屏**讲义（失败时退回主区 Echo 页）；用户不需要点任何链接；
  - **左侧栏「Echo」**（`sidebar.panellist`，与 Purge 同级）→ 主区打开 Echo 课程页；
  - 输入框上方「Echo」按钮 → 右侧栏「Echo 课程」tab；
- 右侧栏引导页也有入口。页面是 `/plugins/echo/`（课程页）的 iframe，保留会话上下文；
- Web 半：`/plugins/echo/` 课程页 + `/plugins/echo/module.html` 模块页 + `/plugins/echo/lesson.html` 讲义阅读器 +
  `/plugins/echo/api/beta/catalog` + `/plugins/echo/beta/<pack>/...` 文件路由。
  课程页里点讲义会在**右栏 iframe 内渲染**，不再打开裸 `.md`。

课程会话使用内置注册的 `course-lead` agent preset：persona 固定为课程主导师，
工具集含 subagent/teammate、ask-user、文件/命令、todo、skill 等；新建课程会话时以
`agentPreset: 'course-lead'` 创建。persona 定义在 `lib/course-preset.cjs`。

## 边界

- **判据不在本插件实现**：`echo_gate` 调的是 Echo 仓库的 `echo check`（E1–E16 唯一实现）。
- 插件只做 **注入 + 桥接 + 展示**；计划、判据、渲染都在 `D:/AI4math teaching/echo/`。
- 桥是 `python -m echo.dsh_bridge <cmd>`，只依赖标准库。

## 安装

已装到 `C:\Users\Lenovo\.dsh\profiles\desktop`：

- `node_modules\@local\dsh-echo` → `D:\deepseek工作区\dsh-bundles\dsh-echo`（junction）；
- profile `package.json`：`dependencies` 加 link，`dsh.profile.bundles` 加 `@local/dsh-echo`；
- bundle 自带的 `cordis.patch.yml` 会插入 `id: echo` 的插件配置。

**必须重启 DSH**（或开关一次插件）才会加载；启动日志出现
`[echo] Echo v1 · pack … · repo …` 即成功。

## config

```yaml
- insert:
    - id: echo
      name: '@local/dsh-echo'
      config:
        enabled: true
        repo: D:/AI4math teaching
        python: C:/Users/Lenovo/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe
        pack: spike
        injectContract: true
        promptOrder: 860
        timeoutMs: 600000
```

## 工具

| 工具 | 作用 |
|---|---|
| `echo_status(pack?)` | 分支/计划/单元/台账现状 |
| `echo_plan(pack?, mode?, limit?, withLayers?)` | 重算学习序（import 默认 / learn 对照） |
| `echo_next(pack?, limit?)` | 台账里还没「已验」的下一批原子 |
| `echo_show(pack?, unit)` | **Agent 主动全屏展示讲义**（写 show 状态，客户端自动打开） |
| `echo_brief(pack?, unit?, atom?)` | **讲义生成输入**：doc 原文/pointer、binder、依赖、课程位置、类型模板 |
| `echo_spec(pack?, unit)` | 校验讲义 spec（E11–E16：claim/例子/witness/provenance/练习/润色） |
| `echo_gate(pack?, noSig?, strict?)` | E1–E8 判据 + 门禁；`strict` 时 E11–E13 也计入（跑 Lean，慢） |
| `echo_frontier(pack?, filter?, limit?)` | 底部候选（按模块聚合，base/content 两栏） |
| `echo_coverage(pack?, source?, section?)` | 参考地图查漏（不排序） |
| `echo_render(pack?)` | 渲染 `units/*.json` |
| `echo_gen(pack?, limit?)` | 生成 `drafts/` 草稿 |
| `echo_course_create(topic, course_id?, background?, depth?, reference?, modules?, completed?)` | agent 课程 intake：写 `courses/<id>.json`、更新课程索引、按 beta module roadmap 生成 prerequisites |
| `echo_answer(pack?, unit?, anchor?, text)` | 把选区问题的回答写回 `packs/.echo-answer.json`；lesson 页轮询后直接在问题卡中显示 |

## Web 页

重启后：

- 对话页输入框上方点 **Echo** → 右侧栏打开课程页；
- 或直接打开 `http://127.0.0.1:<当前 GUI 端口>/plugins/echo/`（课程页；端口以运行时为准）。

### 讲义阅读器

- **点课程页的讲义 → 直接全屏 overlay**（覆盖整个 Echo 页面；右上「关闭讲义」或 Esc 退出）；
- 也支持深链 `?unit=0002` 直接打开对应讲义；
- 字号：正文 17px / 1.8，标题 26/21/18，代码 15px；
- **KaTeX 本地渲染**：`viewer/vendor/katex`（含字体），支持 `$…$`、`$$…$$`、`\(…\)`、`\[…\]`，
  不依赖 CDN；
- **矩形框选提问**：讲义页右上「框选提问」→ 拖出矩形 → 输入问题 → 发送；
  - 自动提取选中文字，KaTeX 公式提取 LaTeX 源；
  - 通过 `postMessage` 到 DSH 页面，client 半调用 `conversation.send` 发进当前会话；
  - 用户只跟 agent 对话，不需要复制粘贴。
- **Echo lecture 也支持框选提问**：`echo/lecture.html` 注入 `viewer/selection-ask.js`，
  框选结果带 `course/pack/unit/anchor`；回答按课程写入 `packs/.echo-answers/<course>.json`，
  避免多门课互相覆盖。

课程页显示 module 列表；module 页显示 unit 列表；`beta.html` 仍保留为全部模块/catalog 视图。

### Beta packs

旧的 `spike` 课程页已退场；主入口是：

```text
/plugins/echo/beta.html
```

它读取 `packs/validation/catalog.json`，列出 beta module/units；点开 unit 会复用同一个
`lesson.html`（`source=beta`）中的 KaTeX 渲染和矩形框选提问。beta 路由：

```text
/plugins/echo/api/beta/catalog
/plugins/echo/beta/<pack>/units.json
/plugins/echo/beta/<pack>/units/U001.md
/plugins/echo/beta/<pack>/preview.html
/plugins/echo/beta/<pack>/echo/lecture.html
```

框选提问消息在旧 `{type:'echo-ask', pack, unit, question, selection}` 基础上增加
`source` 与 `anchor`（例如 `beta::beta-dirac-def::U001`）。

## 离线测试

```powershell
$node='C:\Users\Lenovo\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe'
& $node test/smoke.mjs
```

覆盖：ESM 入口、8 个工具注册、契约注入、`echo_status` 真调 Python 桥、Web status API。
