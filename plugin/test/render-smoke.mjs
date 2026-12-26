/** 直接调 render 路由，确认文件与路径处理没问题。 */
import { apply } from '../index.js'

const routes = []
const ctx = {
  effect(fn) { fn() },
  tools: { register() { return () => {} } },
  webServer: { register(r) { routes.push(r); return () => {} } },
  get: () => null,
}
apply(ctx, {
  repo: process.env.ECHO_REPO || 'D:/AI4math teaching',
  python: process.env.ECHO_PYTHON || 'C:/Users/Lenovo/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe',
  pack: 'spike',
  injectContract: false,
})

const route = routes.find((r) => r.kind === 'prefix' && r.path === '/plugins/echo/render')
if (!route) throw new Error('render 路由未注册')
const captured = []
const res = { statusCode: 0, setHeader() {}, end(b) { captured.push(String(b || '')) } }
await route.handler({ method: 'GET', url: '/plugins/echo/render/spike/0001.md' }, res)
console.log('status:', res.statusCode, 'len:', captured.join('').length)
console.log(captured.join('').slice(0, 80).replace(/\n/g, ' '))
if (res.statusCode !== 200) process.exitCode = 1

const lesson = routes.find((r) => r.kind === 'exact' && r.path === '/plugins/echo/lesson.html')
if (!lesson) throw new Error('lesson.html 路由未注册')
const out = []
const res2 = { statusCode: 0, setHeader() {}, end(b) { out.push(String(b || '')) } }
await lesson.handler({ method: 'GET', url: '/plugins/echo/lesson.html' }, res2)
console.log('lesson status:', res2.statusCode, 'has mdToHtml:', out.join('').includes('mdToHtml'))
if (res2.statusCode !== 200) process.exitCode = 1

const api = routes.find((r) => r.kind === 'prefix' && r.path === '/plugins/echo/api')
const cap = []
const res3 = { statusCode: 0, setHeader() {}, end(b) { cap.push(String(b || '')) } }
await api.handler({ method: 'GET', url: '/plugins/echo/api/show' }, res3)
const shown = JSON.parse(cap.join(''))
console.log('show api:', res3.statusCode, shown.unit || shown.none, shown.nonce ? 'nonce ok' : 'no nonce')
if (res3.statusCode !== 200 || !shown.unit) process.exitCode = 1

const vendor = routes.find((r) => r.kind === 'prefix' && r.path === '/plugins/echo/vendor')
const vcap = []
const res4 = { statusCode: 0, headers: {}, setHeader(k, v) { this.headers[k] = v }, end(b) { vcap.push(b) } }
await vendor.handler({ method: 'GET', url: '/plugins/echo/vendor/katex/katex.min.css' }, res4)
console.log('vendor:', res4.statusCode, 'css bytes:', vcap.join('').length, 'type:', res4.headers['content-type'])
if (res4.statusCode !== 200) process.exitCode = 1
