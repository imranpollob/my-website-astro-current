// Make the 1200x630 share image of every short: public/og/shorts/<slug>.png.
// Usage: npm run og:shorts [-- <slug> ...]   (no slugs: every short)
// Starts `astro dev`, opens /og/shorts/<slug>/ in headless Chrome (google-chrome) and screenshots it.
import { spawn } from "node:child_process"
import { mkdirSync, readdirSync, rmSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import sharp from "sharp"

const DEV_PORT = 4391
const CDP_PORT = 9391
const sleep = ms => new Promise(r => setTimeout(r, ms))

const slugs = process.argv.slice(2).length
  ? process.argv.slice(2)
  : readdirSync("src/content/shorts").filter(f => f.endsWith(".yaml")).map(f => f.slice(0, -5))
mkdirSync("public/og/shorts", { recursive: true })

const dev = spawn("npx", ["astro", "dev", "--port", String(DEV_PORT)], { stdio: "ignore", detached: true })
const profile = join(tmpdir(), `short-og-${process.pid}`)
const chrome = spawn("google-chrome", ["--headless=new", `--remote-debugging-port=${CDP_PORT}`, "--no-first-run", `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" })
const stop = async () => {
  try { process.kill(-dev.pid) } catch {}
  const closed = new Promise(r => chrome.once("exit", r))
  chrome.kill()
  await Promise.race([closed, sleep(5000)])
  rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 })
}

try {
  const base = `http://localhost:${DEV_PORT}`
  let ready = false
  for (let i = 0; i < 120 && !ready; i++) { try { ready = (await fetch(base)).ok } catch { await sleep(500) } }
  if (!ready) throw new Error("astro dev did not start")
  let version
  for (let i = 0; i < 50 && !version; i++) { try { version = await (await fetch(`http://127.0.0.1:${CDP_PORT}/json/version`)).json() } catch { await sleep(200) } }
  const target = await (await fetch(`http://127.0.0.1:${CDP_PORT}/json/new?about:blank`, { method: "PUT" })).json()
  const ws = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise(r => (ws.onopen = r))
  let id = 0
  const pending = new Map()
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id) } }
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
  await send("Page.enable")
  await send("Emulation.setDeviceMetricsOverride", { width: 1200, height: 630, deviceScaleFactor: 1, mobile: false })
  // Figures outside the player show their finished picture; reduced motion makes sure nothing is mid-animation.
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] })

  for (const slug of slugs) {
    await send("Page.navigate", { url: `${base}/og/shorts/${slug}/` })
    await sleep(1500)
    await send("Runtime.evaluate", { expression: "document.fonts.ready.then(() => true)", awaitPromise: true })
    await sleep(300)
    const shot = await send("Page.captureScreenshot", { format: "png", clip: { x: 0, y: 0, width: 1200, height: 630, scale: 1 } })
    if (!shot.result?.data) throw new Error(`no screenshot for ${slug}`)
    // A 256-colour palette keeps each image near 50 KB with no visible change.
    await sharp(Buffer.from(shot.result.data, "base64")).png({ compressionLevel: 9, palette: true, quality: 95, dither: 0.5 }).toFile(`public/og/shorts/${slug}.png`)
    console.log(`public/og/shorts/${slug}.png`)
  }
  ws.close()
} finally {
  await stop()
}
