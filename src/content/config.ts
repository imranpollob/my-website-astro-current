import { defineCollection, z } from "astro:content"
import { SONGS } from "../components/shorts/music-styles"
import { PLAYLIST_IDS } from "../lib/playlists"

// Structured site content (research, projects, experience) lives in src/data.
const legal = defineCollection({
  type: "content",
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
  }),
})

// Shorts: tap-through animated explainers. One YAML file per short in src/content/shorts/.
// A figure name like "oauth/valet-key" maps to src/components/shorts/figures/oauth/ValetKey.astro.
const figure = z.string().regex(/^[a-z0-9-]+\/[a-z0-9-]+$/, 'Use "folder/figure-name", e.g. "oauth/valet-key"')

const conceptCard = z
  .object({
    label: z.string().optional(), // small lime line above the title; not narrated
    title: z.string(),
    text: z.string(),
    figure,
    // Phrases in `text` that link to another short: `to` is its slug. See components/shorts/links.ts.
    links: z.array(z.object({ text: z.string(), to: z.string().regex(/^[a-z0-9-]+$/) }).strict()).optional(),
  })
  .strict()

const quizCard = z
  .object({
    prompt: z.string().default("Tap your answer."), // line under "Quick check"
    quiz: z
      .array(
        z
          .object({
            q: z.string(),
            options: z.array(z.string()).min(2).max(3),
            answer: z.number().int().min(0), // index into options
            why: z.string(),
          })
          .strict()
          .refine(item => item.answer < item.options.length, "answer must point to one of the options"),
      )
      .min(1)
      .max(3),
  })
  .strict()

const recapCard = z
  .object({
    recap: z
      .object({
        points: z.array(z.object({ title: z.string(), text: z.string() }).strict()).min(1).max(3),
        tagline: z.string(),
      })
      .strict(),
  })
  .strict()

const shorts = defineCollection({
  type: "data",
  schema: z
    .object({
      title: z.string(),
      summary: z.string(),
      date: z.coerce.date(),
      updated: z.coerce.date().optional(),
      tags: z.array(z.string()).min(1),
      draft: z.boolean().default(false),
      // Required: one of the 8 tracks in music-styles.ts, rotated in feed order (see docs/shorts-blueprint.md, Music).
      music: z.enum(SONGS.map(s => s.id) as [string, ...string[]]),
      // Optional: this short is part `part` of a playlist in src/lib/playlists.ts.
      playlist: z.object({ id: z.enum(PLAYLIST_IDS), part: z.number().int().min(1) }).strict().optional(),
      narration: z.string().optional(), // use another short's recorded narration (its slug), e.g. for copies
      cover: z
        .object({
          figure,
          intro: z.string(), // narrated text under the cover title
          size: z.number().min(30).max(40).default(40), // cover title size in px
        })
        .strict(),
      sources: z.array(z.object({ title: z.string(), url: z.string().url() }).strict()).min(1),
      cards: z.array(z.union([conceptCard, quizCard, recapCard])).min(3),
    })
    .strict()
    .superRefine((short, ctx) => {
      const last = short.cards.at(-1)
      const quiz = short.cards.at(-2)
      if (!last || !("recap" in last)) ctx.addIssue({ code: "custom", path: ["cards"], message: "The last card must be a recap card" })
      if (!quiz || !("quiz" in quiz)) ctx.addIssue({ code: "custom", path: ["cards"], message: "The second-to-last card must be a quiz card" })
    }),
})

export const collections = { legal, shorts }
