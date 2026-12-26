/**
 * @local/dsh-echo — 稳定入口（ESM）
 *
 * 逻辑全在 lib/impl.cjs。ESM 按 URL 缓存；CJS 的 require 缓存可以显式删掉，
 * 于是「改 impl.cjs ⟹ 开关一次插件」即可生效。
 *
 * ★ apply 必须同步（Cordis 的 effect 只在 apply 的同步执行期挂到 fiber 上）。
 */

import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)

const IMPL = './lib/impl.cjs'

export const name = 'echo'
export const inject = ['tools', 'systemPrompt', 'webServer']

export function apply(ctx, config) {
  let resolved = null
  try {
    resolved = require.resolve(IMPL)
  } catch {
    resolved = null
  }
  if (resolved) delete require.cache[resolved]
  return require(IMPL).apply(ctx, config || {})
}
