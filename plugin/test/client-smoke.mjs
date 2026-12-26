/**
 * 离线冒烟：模拟 DSH client 的 ModuleLoader，加载 client.js 并检查
 * 右侧栏 tab、正文 slot、输入框入口是否注册，入口点击是否 openTab。
 */
let loaded = null
globalThis.fetch = undefined
globalThis.window = {
  __ModuleLoader__: { load: (def) => { loaded = def } },
  open: () => { throw new Error('should not fall back') },
  addEventListener: () => {},
  removeEventListener: () => {},
  location: { origin: 'http://local' },
}

await import('../client.js')
if (!loaded || loaded.id !== '@local/dsh-echo') throw new Error('client bundle 未加载')

const React = { createElement: (...args) => ({ type: args[0], props: args[1] || {} }) }
const mod = loaded.factory((name) => {
  if (name === 'react') return React
  throw new Error('unexpected require: ' + name)
})

const regs = { tabs: [], slots: [], effects: 0, opened: null }
const ctx = {
  effect(fn) { regs.effects += 1; fn() },
  sidebarRightTabs: { register(t) { regs.tabs.push(t); return () => {} } },
  slots: {
    inject(_name, fn) { fn() },
    register(spec, comp) { regs.slots.push([spec, comp]); return () => {} },
  },
  sidebarRight: { openTab(kind) { regs.opened = kind } },
  layout: { openRightbar(track, fullscreen) { regs.fullscreen = fullscreen } },
  sessions: {
    list: { getSnapshot: () => ({ byId: {} }) },
    scope: () => null,
  },
}

mod.apply(ctx)
console.log('inject:', mod.inject.join(','))
console.log('tabs:', regs.tabs.map((t) => t.kind).join(','))
console.log('slots:', regs.slots.map(([s]) => s.name + (s.id ? ':' + s.id : '')).join(','))
if (regs.tabs[0]?.kind !== 'echo-course') throw new Error('tab kind 不对')
for (const need of ['sidebar.panellist', 'main', 'sidebar.right.pane.tab', 'conversation.input.dock']) {
  if (!regs.slots.some(([s]) => s.name === need)) throw new Error('缺少 slot: ' + need)
}
const dock = regs.slots.find(([s]) => s.name === 'conversation.input.dock')
if (!dock) throw new Error('输入框入口未注册')
const el = dock[1]({})
el.props.onClick()
console.log('entry opens:', regs.opened)
if (regs.opened !== 'echo-course') throw new Error('入口没有打开 echo-course')
