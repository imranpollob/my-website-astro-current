// Search and share metadata for Shorts: share images and schema.org JSON-LD.
import { existsSync } from "node:fs"
import { SITE } from "@consts"
import { PLAYLISTS } from "./playlists"
import { playlistUrl, shortUrl, type Playlist, type Short } from "./shorts"

/** The short's 1200x630 share image (made by `npm run og:shorts`), or undefined to use the site default. */
export function shortImage(short: Short): string | undefined {
  const path = `/og/shorts/${short.id}.png`
  return existsSync(`public${path}`) ? path : undefined
}

const author = (site: URL) => ({ "@type": "Person", name: SITE.AUTHOR, url: site.href })

/** LearningResource for one short: what it teaches, when, by whom, its playlist and its sources. */
export function shortSchema(short: Short, site: URL) {
  const { title, summary, date, updated, tags, sources, playlist, cards } = short.data
  const image = shortImage(short)
  const quiz = cards.find(card => "quiz" in card)
  return {
    "@context": "https://schema.org",
    "@type": "LearningResource",
    name: title,
    headline: title,
    description: summary,
    url: new URL(shortUrl(short), site).href,
    ...(image && { image: new URL(image, site).href }),
    datePublished: date.toISOString(),
    ...(updated && { dateModified: updated.toISOString() }),
    inLanguage: "en",
    author: author(site),
    publisher: author(site),
    keywords: tags.join(", "),
    learningResourceType: "Animated explainer with narration and a quiz",
    isAccessibleForFree: true,
    timeRequired: `PT${Math.max(1, Math.round((cards.length + 1) * 0.3))}M`,
    ...(playlist && {
      isPartOf: {
        "@type": "CreativeWorkSeries",
        name: `${PLAYLISTS[playlist.id].title} shorts`,
        url: new URL(playlistUrl(playlist.id), site).href,
      },
      position: playlist.part,
    }),
    ...(quiz && "quiz" in quiz && {
      hasPart: {
        "@type": "Quiz",
        name: `${title}: quick check`,
        hasPart: quiz.quiz.map(item => ({
          "@type": "Question",
          name: item.q,
          acceptedAnswer: { "@type": "Answer", text: item.options[item.answer] },
        })),
      },
    }),
    citation: sources.map(source => ({ "@type": "CreativeWork", name: source.title, url: source.url })),
  }
}

/** CreativeWorkSeries for a playlist page, with its parts as an ordered ItemList. */
export function playlistSchema(playlist: Playlist, site: URL) {
  const url = new URL(playlistUrl(playlist.id), site).href
  return {
    "@context": "https://schema.org",
    "@type": "CreativeWorkSeries",
    name: `${playlist.title} shorts`,
    description: playlist.description,
    url,
    inLanguage: "en",
    author: author(site),
    hasPart: {
      "@type": "ItemList",
      itemListOrder: "https://schema.org/ItemListOrderAscending",
      numberOfItems: playlist.shorts.length,
      itemListElement: playlist.shorts.map((short, i) => ({
        "@type": "ListItem",
        position: i + 1,
        name: short.data.title,
        url: new URL(shortUrl(short), site).href,
      })),
    },
  }
}
