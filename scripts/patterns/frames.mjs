// Usage: node scripts/patterns/frames.mjs <cdpPort> <shortUrl> <outDir> <card:time,time,...> ...
// Opens each card at 360x640 and saves screenshots at the given seconds after load.
// Card numbers count the cover as 1. Times are seconds after the card opens; use a long time (e.g. 15) for the finished state,
// or "end": wait 2 seconds, jump every figure animation to its end, and save c<card>-tend.png (fast, for reviews).
// Prints the blueprint overflow check for every card. Needs a running server (the shared dev server).
// Also prints the blueprint overflow check for the whole short.
import { spawn } from "node:child_process"
import { writeFileSync, mkdtempSync, rmSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"

const [port, base, out, ...specs] = process.argv.slice(2)
const PORT = Number(port)
const profile = mkdtempSync(join(tmpdir(), "cdp-"))
// The profile is about 200 MB: remove it when this script exits, however it exits.
// Stop Chrome, wait until it has exited (it writes to the profile until then), then delete the profile.
async function quit(code) {
  try { chrome.kill() } catch {}
  if (chrome.exitCode === null && chrome.signalCode === null) await new Promise(r => { chrome.once("exit", r); setTimeout(r, 5000) })
  rmSync(profile, { recursive: true, force: true })
  process.exit(code)
}
process.on("uncaughtException", e => { console.error(e); quit(1) })
process.on("unhandledRejection", e => { console.error(e); quit(1) })
process.on("SIGINT", () => quit(130))
process.on("SIGTERM", () => quit(143))
const chrome = spawn("google-chrome", ["--headless=new", `--remote-debugging-port=${PORT}`, "--no-first-run", "--mute-audio", `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" })
const sleep = ms => new Promise(r => setTimeout(r, ms))
let v
for (let i = 0; i < 50 && !v; i++) { try { v = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json() } catch { await sleep(200) } }
const target = await (await fetch(`http://127.0.0.1:${PORT}/json/new?about:blank`, { method: "PUT" })).json()
const ws = new WebSocket(target.webSocketDebuggerUrl)
await new Promise(r => (ws.onopen = r))
let id = 0
const pending = new Map()
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id) } }
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
await send("Page.enable")
await send("Emulation.setDeviceMetricsOverride", { width: 360, height: 640, deviceScaleFactor: 1, mobile: true })

for (const spec of specs) {
  const [card, times] = spec.split(":")
  await send("Page.navigate", { url: "about:blank" })
  await sleep(300)
  await send("Page.navigate", { url: `${base}#${card}` })
  const t0 = Date.now()
  for (const t of times.split(",").map(x => (x === "end" ? x : Number(x)))) {
    if (t === "end") {
      await sleep(2000)
      await send("Runtime.evaluate", { expression: `document.getAnimations().forEach(a => { if (a.effect?.target?.closest?.("svg") && a.effect.getComputedTiming().iterations !== Infinity) try { a.finish() } catch {} })` })
      await sleep(400)
    } else {
      const wait = t * 1000 - (Date.now() - t0)
      if (wait > 0) await sleep(wait)
    }
    const r = await send("Page.captureScreenshot", { format: "png" })
    writeFileSync(join(out, `c${card}-t${t}.png`), Buffer.from(r.result.data, "base64"))
  }
}

const check = `(() => { const slug = location.pathname.split("/").filter(Boolean).pop(); const slide = document.querySelector(\'[data-short-player][data-slug="\' + slug + \'"]\');
  return [...slide.querySelectorAll(".story-card")].map((c, i) => { const inner = c.querySelector(".quiz,.recap");
  const over = c.scrollHeight - c.clientHeight; const io = inner ? inner.scrollHeight - inner.clientHeight : 0;
  return "#" + (i + 1) + " " + (over > 0 || io > 0 ? "OVERFLOW " + Math.max(over, io) + "px" : "ok") }).join("  ") })()`
const r = await send("Runtime.evaluate", { expression: check, returnByValue: true })
console.log(r.result.result.value)
ws.close()
await quit(0)
