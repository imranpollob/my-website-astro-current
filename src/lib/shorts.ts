import { getCollection, type CollectionEntry } from "astro:content"

export type Short = CollectionEntry<"shorts">
export type ShortCard = Short["data"]["cards"][number]

/** Published shorts, newest first. Drafts show up only in `astro dev`. */
export async function getShorts(): Promise<Short[]> {
  const shorts = await getCollection("shorts", short => import.meta.env.DEV || !short.data.draft)
  return shorts.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf())
}

export const shortUrl = (short: Short) => `/shorts/${short.id}/`
