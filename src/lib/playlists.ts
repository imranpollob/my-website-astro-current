// Shorts playlists: series of shorts watched in order. A short joins one with
// `playlist: { id, part }` in its YAML. Playlists show first on /shorts/, in this order.
export const PLAYLISTS = {
  go: {
    title: "Go",
    // Page title of /shorts/playlists/go/ (the part count is added after it).
    seoTitle: "Learn Go for Blockchain Infrastructure",
    description: "Go for blockchain infrastructure, from the first build to a full service.",
    // Lead paragraph on the playlist page (/shorts/playlists/go/).
    intro:
      "Learn the Go programming language the way blockchain infrastructure teams use it. The series starts with modules, types, slices and errors, moves on to goroutines, channels, context and worker pools, and ends with JSON-RPC, Postgres, testing, go-ethereum, reorg safety and observability in one complete service. Each short is a few animated, narrated cards with a quick quiz, and every code sample compiles.",
  },
} as const

export type PlaylistId = keyof typeof PLAYLISTS
export const PLAYLIST_IDS = Object.keys(PLAYLISTS) as [PlaylistId, ...PlaylistId[]]
