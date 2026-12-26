/**
 * @local/dsh-echo — 浏览器半（client）
 *
 * 入口：对话输入框上方的「Echo」按钮（conversation.input.dock）。
 * 点击后在**右侧栏**打开 Echo 课程页（iframe /plugins/echo/），
 * 保留会话上下文，不需要切浏览器标签。
 *
 * 为什么用 iframe：课程页由宿主半的静态路由提供，数据每次请求都是新的；
 * 不在 client bundle 里重复实现一份状态。
 */
window.__ModuleLoader__.load({
  id: '@local/dsh-echo',
  factory: (require) => {
    const React = require('react')

    const TAB_ID = '@local/dsh-echo/course'
    const TAB_KIND = 'echo-course'
    const PAGE = '/plugins/echo/'

    const show = { pack: null, unit: null, nonce: null }
    const showListeners = new Set()
    const isBetaPack = (p) => String(p || '').startsWith('beta-')

    function publishShow(next) {
      show.pack = next.pack
      show.unit = next.unit
      show.course = next.course || ''
      show.nonce = next.nonce
      for (const fn of showListeners) {
        try { fn({ ...show }) } catch { /* ignore */ }
      }
    }

    function useShow() {
      const [value, setValue] = React.useState({ ...show })
      React.useEffect(() => {
        showListeners.add(setValue)
        return () => { showListeners.delete(setValue) }
      }, [])
      return value
    }

    function EchoPane() {
      const s = useShow()
      const src = s.unit && isBetaPack(s.pack)
        ? `/plugins/echo/lesson.html?source=beta&pack=${encodeURIComponent(s.pack)}&unit=${encodeURIComponent(s.unit)}&course=${encodeURIComponent(s.course || '')}&v=${encodeURIComponent(s.nonce || '')}`
        : PAGE
      return React.createElement('iframe', {
        src,
        title: 'Echo 课程',
        style: { width: '100%', height: '100%', border: '0', background: '#0b1220' },
      })
    }

    function EchoGlyph(props) {
      const size = (props && props.size) || 16
      return React.createElement('span', {
        style: { fontSize: size, fontWeight: 700, lineHeight: 1 },
      }, 'E')
    }

    function EchoButton() {
      return React.createElement(
        'button',
        {
          type: 'button',
          title: 'Echo 课程（右侧栏）',
          onClick: () => {
            try {
              ctx.sidebarRight.openTab(TAB_KIND)
            } catch (e) {
              // 右侧栏不可用时退化为新标签页，保证入口永远可达
              window.open(PAGE, '_blank', 'noopener')
            }
          },
          style: {
            display: 'inline-flex',
            alignItems: 'center',
            gap: 6,
            padding: '4px 10px',
            borderRadius: 8,
            border: '1px solid var(--dsw-alias-border-l2, #334155)',
            background: 'transparent',
            color: 'inherit',
            cursor: 'pointer',
            font: 'inherit',
          },
        },
        'Echo',
      )
    }

    let ctx
    let currentSessionId = null

    function formatAsk(d) {
      const sel = d.selection || {}
      const lines = [
        '【Echo 选区提问】',
        `课程：${d.course || '(未指定)'}`,
        `讲义：${d.pack || 'beta-trim'} / ${d.unit || '?'}`,
        `anchor：${d.anchor || `${d.pack || 'beta-trim'}::${d.unit || '?'}`}`,
        `问题：${d.question || ''}`,
      ]
      if (sel.text) lines.push('', '选中文字：', sel.text)
      if (sel.latex && sel.latex.length) lines.push('', '选中公式（LaTeX）：', ...sel.latex.map((x) => '$' + x + '$'))
      lines.push('', `请结合讲义上下文回答。回答完成后，调用 echo_answer(course=${d.course || 'measure-theory'}, pack=${d.pack || 'beta-trim'}, unit=${d.unit || '?'}, anchor=${d.anchor || ''}, text=...) 把同一回答写回阅读页；text 用可直接阅读的中文 MNL，并保持数学公式的 $...$ 分隔符。`)
      return lines.join('\n')
    }

    function activeSessionId() {
      if (currentSessionId) return currentSessionId
      try {
        const byId = ctx.sessions.list.getSnapshot().byId
        const hit = Object.values(byId).find((s) => s && !s.blank && ((s.retainedBy && s.retainedBy.mainView) || 0) > 0)
        return hit && hit.id
      } catch { return undefined }
    }

    async function courseSessionId(courseId) {
      if (!courseId) return null
      try {
        const r = await fetch('/plugins/echo/api/course?course=' + encodeURIComponent(courseId), { cache: 'no-store' })
        const c = await r.json()
        return c && c.session_id ? c.session_id : null
      } catch { return null }
    }

    async function askFromSelection(d) {
      const text = formatAsk(d)
      const sid = (await courseSessionId(d.course)) || activeSessionId()
      if (!sid) {
        console.warn('[echo-client] 选区提问：找不到当前会话')
        return
      }
      try {
        const actx = ctx.sessions.scope(sid)
        const conversation = actx && actx.get('conversation')
        if (!conversation || typeof conversation.send !== 'function') {
          console.warn('[echo-client] 选区提问：conversation.send 不可用')
          return
        }
        conversation.send(text).catch((e) => console.warn('[echo-client] 选区提问发送失败', e))
      } catch (e) {
        console.warn('[echo-client] 选区提问异常', e)
      }
    }

    async function startCourseFromTopic(d) {
      const topic = String((d && d.topic) || '').trim()
      if (!topic) return
      const text = `我想学：${topic}。

请按课程 intake 流程处理：
1. 先检索 Mathlib 相关内容，用 module 依赖递归确定一个粗略范围；
2. 用 MNL 简述你判断的前置基础，问我是否具备；
3. 问我目标程度、参考书或目录；
4. 我确认后，调用 echo_course_create 立项（course_id、modules 用 beta pack 列表）；
5. 基于 module roadmap 给出计划，并开始第一个模块。`
      try {
        const active = activeSessionId()
        const row = active && ctx.sessions.list.getSnapshot().byId[active]
        const request = row && row.cwd ? { cwd: row.cwd } : {}
        let sid
        try {
          sid = await ctx.sessions.create({ ...request, agentPreset: 'course-lead' })
        } catch (e) {
          console.warn('[echo-client] course-lead preset unavailable, using default', e)
          sid = await ctx.sessions.create(request)
        }
        const prompt = text + `\n\n【课程会话绑定】本次新会话的 DSH session_id = ${sid}。调用 echo_course_create 时必须传 session_id=${sid}。你负责课程 intake、计划、检查/润色、回答读者问题、维护 completed_modules；具体的 module/unit 讲义与证明编写交给 teammate/subagent，不要把所有写作都塞进主上下文。`
        await ctx.sessions.using(sid, { source: 'gateway' }, async (reference) => {
          const actx = (reference && reference.binding && reference.binding.ctx) || ctx.sessions.scope(sid)
          const conversation = actx && actx.get('conversation')
          if (!conversation || typeof conversation.send !== 'function') throw new Error('新课程会话的 conversation.send 不可用')
          await conversation.send(prompt)
        })
        try { ctx.uiWorkspace.openSession(sid) } catch (e) { console.warn('[echo-client] 打开新课程会话失败', e) }
      } catch (e) {
        console.warn('[echo-client] 课程 intake 异常', e)
      }
    }

    function apply(context) {
      ctx = context
      console.log('[echo-client] apply')

      context.effect(() => {
        const onMessage = (e) => {
          if (e.origin !== location.origin) return
          const d = e.data
          if (!d) return
          if (d.type === 'echo-start-course') {
            startCourseFromTopic(d)
            return
          }
          if (d.type !== 'echo-ask') return
          askFromSelection(d)
        }
        window.addEventListener('message', onMessage)
        return () => window.removeEventListener('message', onMessage)
      }, 'echo: selection ask')

      // agent 调 echo_show ⟹ 写 packs/.echo-show.json；这里轮询并按 nonce 自动全屏打开。
      context.effect(() => {
        if (typeof fetch !== 'function') return () => {}
        let last = null
        let stopped = false
        const tick = async () => {
          if (stopped) return
          try {
            const r = await fetch('/plugins/echo/api/show', { cache: 'no-store' })
            const j = await r.json()
            if (!j || j.none || !j.nonce) return
            if (!isBetaPack(j.pack)) return
            if (last === null) { last = j.nonce; return }
            if (j.nonce === last) return
            last = j.nonce
            publishShow({ pack: j.pack, unit: j.unit, course: j.course || '', nonce: j.nonce })
            try {
              context.sidebarRight.openTab(TAB_KIND)
              context.layout.openRightbar('push', true)
            } catch (e) {
              console.warn('[echo-client] rightbar failed, fallback to main panel', e)
              try { context.layout.selectPanel('dsh-echo') } catch { /* ignore */ }
            }
          } catch { /* 网络/未登录时静默 */ }
        }
        tick()
        const timer = setInterval(tick, 1500)
        return () => { stopped = true; clearInterval(timer) }
      }, 'echo: poll show')

      context.effect(() => context.sidebarRightTabs.register({
        id: TAB_ID,
        kind: TAB_KIND,
        priority: 'extension',
        keepMounted: true,
        title: () => 'Echo 课程',
        guide: [{
          id: 'echo',
          order: 10,
          title: () => 'Echo 课程',
          description: () => '反向教学：计划、讲义、门禁',
        }],
      }), 'echo: sidebar type')

      context.slots.inject('sidebar.panellist', () => context.slots.register({
        name: 'sidebar.panellist',
        id: 'dsh-echo',
        order: 31,
        label: 'Echo 平台',
      }, EchoGlyph))

      context.slots.inject('main', () => context.slots.register({
        name: 'main',
        key: 'dsh-echo',
      }, EchoPane))

      context.slots.inject('sidebar.right.pane.tab', () => context.slots.register({
        name: 'sidebar.right.pane.tab',
        key: TAB_ID,
      }, EchoPane))

      context.slots.inject('conversation.input.dock', () => context.slots.register({
        name: 'conversation.input.dock',
        id: 'echo-open',
        order: 30,
        inject: (sessionId) => {
          currentSessionId = sessionId
          return {}
        },
      }, EchoButton))
    }

    return { apply, inject: ['sidebarRight', 'sidebarRightTabs', 'slots', 'layout', 'sessions', 'uiWorkspace'] }
  },
})
