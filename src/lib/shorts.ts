import { getCollection, type CollectionEntry } from "astro:content"
import { PLAYLISTS, PLAYLIST_IDS, type PlaylistId } from "./playlists"

export type Short = CollectionEntry<"shorts">
export type ShortCard = Short["data"]["cards"][number]

/** Published shorts, newest first. Drafts show up only in `astro dev`. */
export async function getShorts(): Promise<Short[]> {
  const shorts = await getCollection("shorts", short => import.meta.env.DEV || !short.data.draft)
  return shorts.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf())
}

/**
 * Order for the /shorts/ feed: newest first, except that consecutive shorts from the
 * same playlist (a series released together) read in part order. A single part added
 * later is its own run, so it still shows at the top.
 */
export function feedOrder(shorts: Short[]): Short[] {
  const byDate = [...shorts].sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf())
  const out: Short[] = []
  for (let i = 0; i < byDate.length; ) {
    const id = byDate[i].data.playlist?.id
    let j = i + 1
    if (id) while (j < byDate.length && byDate[j].data.playlist?.id === id) j++
    out.push(...byDate.slice(i, j).sort((a, b) => (a.data.playlist?.part ?? 0) - (b.data.playlist?.part ?? 0)))
    i = j
  }
  return out
}

/** The shorts of a short's playlist in part order, or undefined if it has none. */
export function playlistShorts(short: Short, shorts: Short[]): Short[] | undefined {
  const id = short.data.playlist?.id
  if (!id) return undefined
  return shorts.filter(s => s.data.playlist?.id === id).sort((a, b) => a.data.playlist!.part - b.data.playlist!.part)
}

export const shortUrl = (short: Short) => `/shorts/${short.id}/`
export const playlistUrl = (id: string) => `/shorts/playlists/${id}/`

export interface Playlist {
  id: PlaylistId
  title: string
  description: string
  shorts: Short[] // in part order
}

/** Playlists that have at least one published short, in PLAYLISTS order. */
export function getPlaylists(shorts: Short[]): Playlist[] {
  return PLAYLIST_IDS.map(id => ({
    id,
    ...PLAYLISTS[id],
    shorts: shorts.filter(s => s.data.playlist?.id === id).sort((a, b) => a.data.playlist!.part - b.data.playlist!.part),
  })).filter(p => p.shorts.length > 0)
}
