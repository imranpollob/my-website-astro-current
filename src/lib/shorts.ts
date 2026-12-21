import { getCollection, type CollectionEntry } from "astro:content"
import { PLAYLISTS, PLAYLIST_IDS, type PlaylistId } from "./playlists"

export type Short = CollectionEntry<"shorts">
export type ShortCard = Short["data"]["cards"][number]

/** Published shorts, newest first. Drafts show up only in `astro dev`. */
export async function getShorts(): Promise<Short[]> {
  const shorts = await getCollection("shorts", short => import.meta.env.DEV || !short.data.draft)
  return shorts.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf())
}

/** The shorts of a short's playlist in part order, or undefined if it has none. */
export function playlistShorts(short: Short, shorts: Short[]): Short[] | undefined {
  const id = short.data.playlist?.id
  if (!id) return undefined
  return shorts.filter(s => s.data.playlist?.id === id).sort((a, b) => a.data.playlist!.part - b.data.playlist!.part)
}

/** Search text for the /shorts/ search box: each lowercase word once, separated by spaces.
 *  The box's script splits the query the same way. */
export const searchWords = (text: string) => [...new Set(text.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean))].join(" ")

export const shortUrl = (short: Short) => `/shorts/${short.id}/`
export const playlistUrl = (id: string) => `/shorts/playlists/${id}/`

export interface Playlist {
  id: PlaylistId
  title: string
  description: string
  shorts: Short[] // in part order
}

/** The shorts of a playlist, in part order. */
function shortsOf(id: PlaylistId, shorts: Short[]): Short[] {
  return shorts.filter(s => s.data.playlist?.id === id).sort((a, b) => a.data.playlist!.part - b.data.playlist!.part)
}

/** Playlists that have at least one published short, in PLAYLISTS order. */
export function getPlaylists(shorts: Short[]): Playlist[] {
  return PLAYLIST_IDS.map(id => ({
    id,
    title: PLAYLISTS[id].title,
    description: PLAYLISTS[id].description,
    shorts: shortsOf(id, shorts),
  })).filter(p => p.shorts.length > 0)
}
