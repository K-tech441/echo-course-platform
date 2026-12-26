(function () {
  const qs = new URLSearchParams(location.search)
  const course = qs.get('course') || ''
  const pack = (document.body && document.body.dataset && document.body.dataset.pack) || ''
  const root = document.querySelector('.wrap') || document.body

  const css = document.createElement('style')
  css.textContent = `
    #qaSelectBtn{position:fixed;right:14px;top:12px;z-index:80;background:#111a2b;color:#38bdf8;border:1px solid #22314d;border-radius:8px;padding:6px 10px;font:inherit;cursor:pointer}
    #qaSelectBtn.on{border-color:#38bdf8}
    #qaSelLayer{position:fixed;inset:0;z-index:90;cursor:crosshair;background:rgba(56,189,248,.04);display:none}
    #qaSelLayer.on{display:block}
    #qaSelBox{position:absolute;border:1.5px solid #38bdf8;background:rgba(56,189,248,.14)}
    #qaPanel{position:fixed;z-index:95;right:20px;bottom:20px;width:min(460px,calc(100vw - 40px));background:#111a2b;color:#e6edf7;border:1px solid #22314d;border-radius:12px;padding:12px;display:none;box-shadow:0 12px 40px rgba(0,0,0,.45)}
    #qaPanel.on{display:block}
    #qaPanel textarea{width:100%;min-height:70px;background:#0b1220;color:#e6edf7;border:1px solid #22314d;border-radius:8px;padding:7px;font:inherit}
    #qaPanel .row{display:flex;gap:8px;justify-content:flex-end;margin-top:8px}
    #qaPanel button{background:#0b1220;color:#e6edf7;border:1px solid #22314d;border-radius:8px;padding:5px 10px;font:inherit;cursor:pointer}
    #qaCase{position:fixed;z-index:94;left:20px;bottom:20px;width:min(440px,calc(100vw - 40px));background:#111a2b;color:#e6edf7;border:1px solid #22314d;border-radius:12px;padding:11px 13px;display:none;font-size:14px}
    #qaCase.on{display:block}
    #qaCase .meta{color:#8aa0c0;font-size:11px;margin-top:5px}
    #qaCase .answer{border-top:1px solid #22314d;margin-top:8px;padding-top:8px}
    #qaCase .k{color:#8aa0c0;font-size:12px}
  `
  document.head.appendChild(css)

  const btn = document.createElement('button')
  btn.id = 'qaSelectBtn'; btn.type = 'button'; btn.textContent = '框选提问'
  document.body.appendChild(btn)
  const layer = document.createElement('div'); layer.id = 'qaSelLayer'
  const box = document.createElement('div'); box.id = 'qaSelBox'; box.hidden = true
  layer.appendChild(box); document.body.appendChild(layer)
  const panel = document.createElement('div'); panel.id = 'qaPanel'
  panel.innerHTML = '<div class="k">针对选中区域提问</div><div id="qaPreview" style="color:#8aa0c0;font-size:13px;margin:6px 0"></div><textarea id="qaText" placeholder="问这块内容，例如：这一步为什么成立？"></textarea><div class="row"><button id="qaCancel" type="button">取消</button><button id="qaSend" type="button">发送到课程会话</button></div>'
  document.body.appendChild(panel)
  const card = document.createElement('div'); card.id = 'qaCase'
  card.innerHTML = '<div class="k">选区问题 / agent 回答</div><div id="qaQ"></div><div class="meta" id="qaMeta"></div><div class="answer" id="qaA"></div>'
  document.body.appendChild(card)

  let dragging = false, sx = 0, sy = 0, current = null
  function escapeHtml(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])) }
  function setMode(on) { layer.classList.toggle('on', on); btn.classList.toggle('on', on); if (!on) { box.hidden = true; box.style.width = box.style.height = '0px' } }
  btn.addEventListener('click', () => setMode(!layer.classList.contains('on')))
  layer.addEventListener('mousedown', (e) => {
    if (e.button !== 0) return
    dragging = true; sx = e.clientX; sy = e.clientY; box.hidden = false
    box.style.left = sx + 'px'; box.style.top = sy + 'px'; box.style.width = box.style.height = '0px'; e.preventDefault()
  })
  window.addEventListener('mousemove', (e) => {
    if (!dragging) return
    const x = Math.min(sx, e.clientX), y = Math.min(sy, e.clientY)
    box.style.left = x + 'px'; box.style.top = y + 'px'
    box.style.width = Math.abs(e.clientX - sx) + 'px'; box.style.height = Math.abs(e.clientY - sy) + 'px'
  })
  window.addEventListener('mouseup', (e) => {
    if (!dragging) return
    dragging = false
    const rect = {x: Math.min(sx, e.clientX), y: Math.min(sy, e.clientY), w: Math.abs(e.clientX - sx), h: Math.abs(e.clientY - sy)}
    if (rect.w < 8 || rect.h < 8) { setMode(false); return }
    current = {rect, ...collectSelection(rect)}
    document.getElementById('qaPreview').textContent = current.text || (current.latex.length ? current.latex.join('  ') : '（未提取到文字）')
    panel.classList.add('on'); setMode(false); document.getElementById('qaText').focus()
  })
  window.addEventListener('keydown', (e) => { if (e.key === 'Escape') { panel.classList.remove('on'); setMode(false) } })
  document.getElementById('qaCancel').addEventListener('click', () => panel.classList.remove('on'))
  document.getElementById('qaSend').addEventListener('click', () => {
    const question = document.getElementById('qaText').value.trim()
    if (!question) return
    const unit = current && current.unit ? current.unit : ''
    const anchor = current && current.anchor ? current.anchor : (pack + '::' + unit)
    const msg = {
      type: 'echo-ask', source: 'beta', course, pack, unit, anchor, question,
      selection: {text: current ? current.text : '', latex: current ? current.latex : [], rect: current ? current.rect : null},
    }
    document.getElementById('qaQ').textContent = question
    document.getElementById('qaMeta').textContent = 'anchor: ' + anchor + (course ? ' · course: ' + course : '')
    document.getElementById('qaA').innerHTML = ''
    card.classList.add('on'); panel.classList.remove('on'); document.getElementById('qaText').value = ''
    try { window.parent.postMessage(msg, location.origin) }
    catch { try { window.top.postMessage(msg, location.origin) } catch { /* ignore */ } }
  })

  function intersect(a, b) { return a.left < b.x + b.w && a.right > b.x && a.top < b.y + b.h && a.bottom > b.y }
  function collectSelection(rect) {
    const parts = [], latex = []
    let unit = '', anchor = ''
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT)
    let n
    while ((n = walker.nextNode())) {
      if (!n.textContent.trim()) continue
      const p = n.parentElement
      if (!p || p.closest('.katex')) continue
      try {
        const range = document.createRange(); range.selectNodeContents(n)
        for (const r of range.getClientRects()) if (intersect(r, rect)) { parts.push(n.textContent); break }
      } catch { /* ignore */ }
      if (!unit) {
        const article = p.closest('article[id]')
        if (article) { unit = article.id; anchor = pack + '::' + unit }
      }
    }
    for (const k of root.querySelectorAll('.katex')) {
      if (!intersect(k.getBoundingClientRect(), rect)) continue
      const ann = k.querySelector('annotation[encoding="application/x-tex"]')
      if (ann && ann.textContent) latex.push(ann.textContent)
    }
    return {text: parts.join(' ').replace(/\s+/g, ' ').trim(), latex: [...new Set(latex)], unit, anchor}
  }

  let lastNonce = null
  async function pollAnswer() {
    try {
      const q = course ? '?course=' + encodeURIComponent(course) : ''
      const r = await fetch('/plugins/echo/api/answer' + q, {cache: 'no-store'})
      const a = await r.json()
      if (!a || a.none || a.nonce === lastNonce) return
      if (pack && a.pack && a.pack !== pack) return
      if (course && a.course && a.course !== course) return
      lastNonce = a.nonce
      const box = document.getElementById('qaA')
      box.innerHTML = escapeHtml(a.text || '').replace(/\n/g, '<br>')
      if (window.renderMathInElement) window.renderMathInElement(box, {delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false})
      card.classList.add('on')
    } catch { /* ignore */ }
  }
  setInterval(pollAnswer, 1200)
})()
