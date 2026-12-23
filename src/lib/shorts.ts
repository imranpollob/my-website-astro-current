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

// Common words left out of the card titles' search text: nobody searches for them, and every
// tile carries its search text, so they would only make the /shorts/ page bigger.
const STOP_WORDS = new Set(
  ("a an the and or but if of to in on at by for from with as is are was were be been it its this that these those " +
    "you your we our they their he she his her not no so do does did can could will would should may might must than " +
    "then there here what which who whom whose when where why how all any each every some one two three four five six " +
    "seven eight nine ten into out up down over under again more most less least much many very just only also too own " +
    "same other such both few now still yet ever never let lets get gets got make makes made use uses used way ways").split(" "),
)

/** Words from a short's concept card titles that are not common words and not already in `known`
 *  (the title, summary and tags), each once. They let a search find a short by an idea one of its
 *  cards names, ranked below matches in the title. */
export function cardTitleWords(short: Short, known: string): string {
  const skip = new Set([...STOP_WORDS, ...searchWords(known).split(" ")])
  const titles = short.data.cards.map(card => ("title" in card ? card.title : "")).join(" ")
  return searchWords(titles)
    .split(" ")
    .filter(word => word && !skip.has(word))
    .join(" ")
}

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
