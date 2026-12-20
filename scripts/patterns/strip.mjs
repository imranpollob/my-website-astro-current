// Usage: node scripts/patterns/strip.mjs <out.png> <frame.png> ...
// Puts 360x640 screenshots side by side (top 360px only with --top) for one image to look at.
import sharp from "sharp"
const args = process.argv.slice(2)
const top = args[0] === "--top" ? (args.shift(), true) : false
const [out, ...files] = args
const h = top ? 360 : 640
const tiles = await Promise.all(files.map(f => sharp(f).extract({ left: 0, top: 0, width: 360, height: h }).toBuffer()))
await sharp({ create: { width: 364 * tiles.length, height: h, channels: 3, background: "#ffffff" } })
  .composite(tiles.map((t, i) => ({ input: t, left: i * 364, top: 0 }))).png().toFile(out)
