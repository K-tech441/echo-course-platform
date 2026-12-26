# 课程会话架构（course = session）

目标：一门课程对应一个 DSH 对话；课程主页负责展示，课程会话里的主 agent 负责教学运营，teammates 负责具体讲义/证明生产。

## 1. 角色

```text
Portal / 当前对话
  - 平台入口
  - 选择已有课程
  - 输入“想学点什么？” → 创建课程会话

Course Session（一门课一个 DSH conversation）
  main agent = course lead
    - intake：确认范围/基础/深度/参考书
    - 计划：module 顺序、当前可学 module
    - 派工：把 module/unit 的讲义编写交给 teammate/subagent
    - 验收：检查 teammate 产物、类型/编译/audit、润色
    - 答疑：接收 reader 的选区问题
    - 进度：维护 completed_modules
  teammates / subagents
    - 只写具体 module/unit 的事实/证明/MNL
    - 向 main agent 汇报，不直接维护课程进度
```

## 2. 数据绑定

`courses/<id>.json` 增加：

```json
{
  "id": "measure-theory",
  "agent_role": "course-lead",
  "session_id": "<DSH session id>",
  "completed_modules": ["outermeasure"],
  "modules": [
    {
      "id": "dirac-def",
      "prerequisites": ["outermeasure"]
    }
  ]
}
```

`session_id` 是课程主会话的身份，不等同于 pack id。

## 3. 新建课程流程

```text
course.html: 用户输入主题
  → postMessage {type:'echo-start-course', topic}
  → client.js startCourseFromTopic()
      ctx.sessions.create({cwd})
      ctx.sessions.using(newSessionId, ...)
      conversation.send(intake prompt)
      ctx.uiWorkspace.openSession(newSessionId)
  → 新课程会话中的 agent 进行 intake
  → agent 调用 echo_course_create(..., session_id=<newSessionId>)
  → courses/<id>.json + courses/index.json
  → agent 基于 module roadmap 给出计划，开始第一个 module
```

intake 提示里固定包含：

- 检索 Mathlib 范围；
- 询问已有基础（MNL）；
- 询问目标程度和参考书/目录；
- 立项；
- 计划第一模块。

## 4. 阅读器提问

```text
lesson.html（带 course/pack/unit）
  → postMessage echo-ask {course, pack, unit, anchor, question}
  → client.js 按 course.session_id 找目标会话
  → 若已绑定：发送到课程会话；否则退回当前会话
  → agent 回答
  → echo_answer(course, pack, unit, anchor, text)
  → packs/.echo-answer.json
  → lesson.html 轮询 /plugins/echo/api/answer
  → 同一问题卡显示回答
```

## 5. 进度与权限

- 只有 main agent 写 `completed_modules`；
- reader 页只读；
- teammate 不直接写课程进度；
- `echo_answer` 只是写回答文件，不改变进度；
- 后续可加 `echo_course_update(course_id, completed_modules)`，让 main agent 明确更新进度。

## 6. 平台入口

左侧栏 `Echo` 按钮（与 Purge 并列）注册为 `sidebar.panellist`，进入 `main` 面板的课程页：

```text
/plugins/echo/  → course.html
```

输入框上方的 Echo 按钮仍打开右侧栏课程页；两者都指向同一个课程平台。

## 6.1 Persona preset: `course-lead`

课程会话不使用普通默认 persona。Echo 插件注册一个 DSH agent preset：

```text
id: course-lead
name: 课程主导师
plugins:
  - @deepseek-ai/dsh-persona       (prefix = course-lead contract)
  - agent-instructions / time-context
  - tool-fs / tool-fs-search / tool-pwsh
  - tool-ask-user / tool-todo
  - tool-skill / skill-filesystem
  - tool-subagent / tool-subagent-fork / subagent-control
```

注册代码在 `dsh-echo/lib/course-preset.cjs`，由 `impl.cjs` 在插件加载时通过
`agentPresets.register({id:'course-lead', plugins:[...]})` 注册。

`client.js` 新建课程会话时使用：

```js
ctx.sessions.create({ cwd, agentPreset: 'course-lead' })
```

如果 preset 尚未注册成功，client 会退回默认 preset（并打印 warning）。
主 agent / teammate 分工、派工纪律、进度独占、echo_show/echo_answer 约定都写在
persona prefix 里，而不是靠临时对话提醒。

## 7. 当前实现状态

已实现：

- `ctx.sessions.create` + `ctx.sessions.using` + `uiWorkspace.openSession`；
- `echo_course_create` 支持 `session_id`；
- lesson question 带 `course/anchor`，client 按 `course.session_id` 路由；
- `echo_answer` 带 course 并回写阅读页；
- 课程页显示 learned/available/blocked 三态。

尚未自动化的部分：

- teammate 的创建与派工目前由课程 main agent 按提示词使用 DSH 的 subagent/team 能力；
- `completed_modules` 还没有专门的 `echo_course_update` 写回工具；
- 任意 topic 的 Mathlib 递归范围搜索依赖 main agent 的检索工具，而非独立的 Python course planner；
- 课程会话的归档/删除策略尚未定。
