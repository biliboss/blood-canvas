// How many frames fit: a copy of the canvas (port 18454) fills with one saved frame, and the score shows live on the real canvas.
// Run it in a budget: systemd-run --user --scope -p MemoryMax=12G -p MemorySwapMax=0 -p CPUQuota=600% node load.mjs <empty folder> [frame]
import { createRequire } from 'module'; import { spawn, execSync } from 'child_process'; import fs from 'fs'
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM ?? import.meta.url)('playwright')
const dir = process.argv[2], name = process.argv[3] ?? 'design-system', from = process.env.SCREENS ?? 'canvas', here = import.meta.dirname
const U = 'http://127.0.0.1:18454', LIVE = 'http://127.0.0.1:18453', SCORE = 'teste-de-carga', wait = ms => new Promise(r => setTimeout(r, ms))
const post = (u, frame, act, body = '') => fetch(`${u}/frames/${frame}/${act}`, { method: 'POST', headers: { 'X-Canvas': '1' }, body }).then(async r => { if (!r.ok) throw new Error(`${act} ${r.status} ${await r.text()}`) })
const html = fs.readFileSync(`${from}/${name}.html`, 'utf8'), [w, h] = fs.readFileSync(`${from}/${name}.place`, 'utf8').trim().split(' ').slice(-2).map(Number)
const server = spawn(`${here}/blood-canvas`, [dir, '--port', '18454'], { stdio: 'ignore' })
const pss = pid => { try { return Number(/^Pss:\s+(\d+)/m.exec(fs.readFileSync(`/proc/${pid}/smaps_rollup`, 'utf8'))[1]) / 1024 } catch { return 0 } }
const ticks = pid => { try { const s = fs.readFileSync(`/proc/${pid}/stat`, 'utf8').split(') ')[1].split(' '); return Number(s[11]) + Number(s[12]) } catch { return 0 } }
const tree = pid => { const kids = {}; for (const l of execSync('ps -eo pid=,ppid=').toString().trim().split('\n')) { const [p, q] = l.trim().split(/\s+/); (kids[q] ??= []).push(p) } const out = [], go = p => { out.push(p); (kids[p] ?? []).forEach(go) }; go(String(pid)); return out }
const sum = (pids, f) => pids.reduce((n, p) => n + f(p), 0), f0 = n => Math.round(n).toLocaleString('pt-BR')
const td = (a, bad) => `<td${bad ? ' class="b"' : ''}>${a}</td>`
await wait(500)
await post(LIVE, SCORE, 'begin', 'Quantas telas como o design system cabem')
await post(LIVE, SCORE, 'place', '0 -1300 1880 1220')
await post(LIVE, SCORE, 'html', `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>body{margin:0;padding:48px;background:#111113;color:#f4f4f5;font:28px/1.4 -apple-system,Helvetica,Arial,sans-serif}h1{font-size:64px;letter-spacing:-.03em;line-height:1.1;margin:0 0 12px}p{margin:0 0 24px;color:#d4d4d8}table{border-collapse:collapse;width:100%}td,th{text-align:right;padding:12px 16px;border-bottom:1px solid #52525b}th{font-size:24px;color:#d4d4d8;vertical-align:bottom}.b{color:#fca5a5;font-weight:700}h2{font-size:40px;line-height:1.2}</style></head><body><h1>Quantas telas cabem?</h1><p>Cópias do design system (${w} por ${h}, ${f0(html.length / 1000)} KB). Teto do teste: 6 de 12 núcleos e 12 de 47 GB. Chrome sem placa de vídeo.</p><table><tr><th>Telas<th>Servidor, MB<th>Servidor, % de 1 núcleo<th>Chrome, MB<th>Abrir a página, s<th>Quadros por segundo, vendo tudo<th>Quadros por segundo, de perto<th>Traço novo aparece, ms</tr>`)
const rows = []; let have = 0, stop = ''
const step = async n => {
  for (; have < n; have++) {
    const f = `t${have}`, col = have % 20, row = Math.floor(have / 20)
    await post(U, f, 'begin'); await post(U, f, 'place', `${col * (w + 80)} ${row * (h + 200)} ${w} ${h}`)
    await post(U, f, 'html', html); await post(U, f, 'end')
  }
  const b = await chromium.launchServer({ executablePath: '/usr/bin/google-chrome' }), c = await chromium.connect(b.wsEndpoint())
  try {
    const p = await c.newPage({ viewport: { width: 1600, height: 1000 } }), t = Date.now()
    await p.goto(U)
    await p.waitForFunction(n => { const l = document.querySelectorAll('.frame iframe'); return l.length >= n && [...l].every(i => i.contentDocument?.querySelector('h2:last-of-type')) && !document.querySelector('.frame.open') }, n, { timeout: 90000, polling: 200 })
    await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))
    const open = (Date.now() - t) / 1000
    const pan = () => p.evaluate(() => new Promise(r => {
      const at = [], from = performance.now(), el = document.getElementById('canvas'); let k = 0
      const go = now => { at.push(now); el.dispatchEvent(new WheelEvent('wheel', { deltaX: k++ % 60 < 30 ? 9 : -9, deltaY: 5 * (k % 60 < 30 ? 1 : -1), clientX: 600, clientY: 400, bubbles: true, cancelable: true })); now - from < 3000 ? requestAnimationFrame(go) : r((at.length - 1) * 1000 / (at.at(-1) - at[0])) }
      requestAnimationFrame(go)
    }))
    await p.keyboard.press('1'); await wait(1000); const far = await pan()
    const s0 = ticks(server.pid)
    for (let i = 0; i < 40; i++) await p.evaluate(() => document.getElementById('canvas').dispatchEvent(new WheelEvent('wheel', { deltaY: -40, ctrlKey: true, clientX: 200, clientY: 200, bubbles: true, cancelable: true })))
    await wait(1000); const near = await pan()
    const lags = await p.evaluate(async () => {
      const send = (a, b) => fetch(`/frames/sonda/${a}`, { method: 'POST', headers: { 'X-Canvas': '1' }, body: b }), out = []
      await send('begin', ''); await send('place', '-1500 0 400 300')
      for (let i = 0; i < 15; i++) { const t = performance.now(); await send('html', `<p id="s${i}">x</p>`); while (!document.querySelector('[data-name=sonda] iframe')?.contentDocument?.getElementById(`s${i}`)) { if (performance.now() - t > 20000) break; await new Promise(r => setTimeout(r, 1)) } out.push(performance.now() - t) }
      await send('end', ''); await send('remove', ''); return out.sort((a, b) => a - b)[7]
    })
    const busy = ticks(server.pid); await wait(3000)
    const r = { n, server: pss(server.pid), cpu: (ticks(server.pid) - busy) / 3, chrome: sum(tree(b.process().pid), pss), open, far, near, lag: lags }
    rows.push(r); console.log(JSON.stringify(r))
    await post(LIVE, SCORE, 'html', '<tr>' + td(n) + td(f0(r.server)) + td(f0(r.cpu)) + td(f0(r.chrome), r.chrome > 10000) + td(open.toFixed(1).replace('.', ',')) + td(f0(far), far < 30) + td(f0(near), near < 30) + td(f0(r.lag), r.lag > 1000) + '</tr>')
    if (r.server + r.chrome > 11000) stop = 'a memória do teste chegou ao teto'
    else if (far < 10 && near < 10) stop = 'a tela travou'
  } finally { await c.close().catch(() => {}); await b.close().catch(() => {}) }
}
try {
  for (const n of [1, 10, 25, 50, 100, 200, 400, 800]) {
    await step(n).catch(e => { stop = e.message.split('\n')[0]; console.log(e.message) })
    if (stop) break
  }
  const good = rows.filter(r => r.near >= 30 && r.far >= 30 && r.lag < 1000).at(-1), last = rows.at(-1)
  await post(LIVE, SCORE, 'html', `</table><h2>${good ? `Até ${good.n} telas a página ficou acima de 30 quadros por segundo.` : 'Nenhuma medida ficou acima de 30 quadros por segundo.'}</h2><p>O teste foi até ${last?.n ?? 0} telas. ${stop ? `Parou porque: ${stop.replace(/[<&]/g, '')}.` : 'Não chegou ao teto.'}</p></body></html>`)
  await post(LIVE, SCORE, 'end')
} finally { server.kill() }
