// The /shorts/ search index, fetched when someone starts typing. One row per short, newest first:
// [slug, title, playlist label, words to search besides the title]. Kept small on purpose: the
// feed page no longer carries every short, so this file is what the search box matches against.
import { getShorts, searchWords, cardTitleWords } from "@lib/shorts"
import { PLAYLISTS } from "@lib/playlists"

export async function GET() {
  const rows = (await getShorts()).map(short => {
    const { title, summary, tags, playlist } = short.data
    const part = playlist ? `${PLAYLISTS[playlist.id].title} · Part ${playlist.part}` : ""
    const rest = [summary, ...tags, part].join(" ")
    return [short.id, title, part, searchWords(`${rest} ${cardTitleWords(short, `${title} ${rest}`)}`)]
  })
  return new Response(JSON.stringify(rows), { headers: { "Content-Type": "application/json" } })
}
