// Shorts playlists: series of shorts watched in order. A short joins one with
// `playlist: { id, part }` in its YAML. Playlists show first on /shorts/, in this order.
export const PLAYLISTS = {
  go: {
    title: "Go",
    description: "Go for blockchain infrastructure, from the first build to a full service.",
  },
} as const

export type PlaylistId = keyof typeof PLAYLISTS
export const PLAYLIST_IDS = Object.keys(PLAYLISTS) as [PlaylistId, ...PlaylistId[]]
