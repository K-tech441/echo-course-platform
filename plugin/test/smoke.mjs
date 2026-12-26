/**
 * 离线冒烟：不启 DSH，用假 ctx 加载插件，注册工具并真调一次 echo_status。
 * 用法：node test/smoke.mjs
 * 环境：ECHO_REPO / ECHO_PYTHON 可覆盖默认值。
 */
import { apply } from '../index.js'

const tools = []
const sections = []
const routes = []
const ctx = {
  effect(fn) { fn() },
  tools: { register(t) { tools.push(t); return () => {} } },
  webServer: { register(r) { routes.push(r); return () => {} } },
  get(name) {
    if (name !== 'systemPrompt') return null
    return { section(s) { sections.push(s) } }
  },
}

apply(ctx, {
  repo: process.env.ECHO_REPO || 'D:/AI4math teaching',
  python: process.env.ECHO_PYTHON || 'C:/Users/Lenovo/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe',
  pack: 'spike',
  injectContract: true,
})

console.log('tools:', tools.map((t) => t.name).join(', '))
console.log('routes:', routes.length, 'contract sections:', sections.length)
if (sections[0]) console.log(sections[0].text.split('\n')[0])

const status = tools.find((t) => t.name === 'echo_status')
if (!status) throw new Error('echo_status 未注册')
const r = await status.execute({ pack: 'spike' })
console.log('echo_status ok:', r.ok)
console.log(r.report.split('\n').slice(0, 6).join('\n'))
if (!r.ok) process.exitCode = 1

const show = tools.find((t) => t.name === 'echo_show')
if (!show) throw new Error('echo_show 未注册')
const shown = await show.execute({ pack: 'beta-trim', unit: 'U001', course: 'measure-theory' })
console.log('echo_show ok:', shown.ok, '·', shown.report.split('\n')[0])

// 真调一次 Web API（假 req/res）：beta catalog
const api = routes.find((x) => x.kind === 'prefix' && x.path === '/plugins/echo/api')
if (!api) throw new Error('api 路由未注册')
const captured = []
const res = { statusCode: 0, setHeader() {}, end(b) { captured.push(String(b || '')) } }
await api.handler({ method: 'GET', url: '/plugins/echo/api/beta/catalog' }, res)
const web = JSON.parse(captured.join(''))
console.log('web beta catalog ok:', Array.isArray(web.modules), 'modules:', (web.modules || []).length, 'statusCode:', res.statusCode)
if (!Array.isArray(web.modules)) process.exitCode = 1

// 课程级 API
captured.length = 0
await api.handler({ method: 'GET', url: '/plugins/echo/api/courses' }, res)
const cindex = JSON.parse(captured.join(''))
console.log('web courses ok:', Array.isArray(cindex.courses), 'count:', (cindex.courses || []).length)
if (!Array.isArray(cindex.courses)) process.exitCode = 1

captured.length = 0
await api.handler({ method: 'GET', url: '/plugins/echo/api/course?course=measure-theory' }, res)
const course = JSON.parse(captured.join(''))
console.log('web course ok:', course.id, 'modules:', (course.modules || []).length)
if (course.id !== 'measure-theory' || !(course.modules || []).length) process.exitCode = 1
