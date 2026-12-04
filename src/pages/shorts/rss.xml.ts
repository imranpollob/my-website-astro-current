import rss from "@astrojs/rss"
import type { APIContext } from "astro"
import { SHORTS, SITE } from "@consts"
import { getShorts, shortUrl } from "@lib/shorts"

export async function GET(context: APIContext) {
  const shorts = await getShorts()
  return rss({
    title: `${SITE.TITLE}: ${SHORTS.TITLE}`,
    description: SHORTS.DESCRIPTION,
    site: context.site!,
    items: shorts.map(short => ({
      title: short.data.title,
      description: short.data.summary,
      pubDate: short.data.date,
      link: shortUrl(short),
      categories: short.data.tags,
    })),
    customData: "<language>en-us</language>",
  })
}
