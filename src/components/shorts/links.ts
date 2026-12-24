// In-text links to other shorts. A card lists them as `links: [{ text, to }]`: `text` is a phrase
// that appears in the card's text, `to` is the slug of the short it points to. The card's text
// itself never changes, so its recorded narration and word timings stay valid.
export type Link = { text: string; to: string }
export type Segment = { text: string; href?: string }

/**
 * Split `text` into plain and linked runs. Each link grows to whole words (a trailing "." or "'s"
 * goes inside the link), because the narration splits text on whitespace and a link that ended
 * mid-word would add a word. Throws on a phrase that is missing or a slug that is not published,
 * so a broken link fails the build instead of reaching readers.
 */
export function splitLinks(text: string, links: Link[] | undefined, published: Set<string>, where: string): Segment[] {
  if (!links?.length) return [{ text }]
  const spans: [number, number, string][] = []
  for (const link of links) {
    if (!published.has(link.to)) throw new Error(`${where}: link "${link.text}" points to "${link.to}", which is not a published short`)
    let at = text.indexOf(link.text)
    if (at < 0) throw new Error(`${where}: link text "${link.text}" is not in the card text`)
    let end = at + link.text.length
    while (at > 0 && !/\s/.test(text[at - 1])) at--
    while (end < text.length && !/\s/.test(text[end])) end++
    if (spans.some(([s, e]) => at < e && s < end)) throw new Error(`${where}: links "${link.text}" overlap another link`)
    spans.push([at, end, `/shorts/${link.to}/`])
  }
  spans.sort((a, b) => a[0] - b[0])
  const out: Segment[] = []
  let cursor = 0
  for (const [s, e, href] of spans) {
    if (s > cursor) out.push({ text: text.slice(cursor, s) })
    out.push({ text: text.slice(s, e), href })
    cursor = e
  }
  if (cursor < text.length) out.push({ text: text.slice(cursor) })
  return out
}
