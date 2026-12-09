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
  identity: {
    title: "Identity and Access",
    seoTitle: "Learn Authentication and Access Control",
    description: "How apps know who you are and decide what you may do, from passwords to cloud permissions.",
    intro:
      "Learn how apps prove who you are and decide what you are allowed to do. The series starts with the difference between authentication and authorization, then covers password storage, MFA, sessions, JWTs, OAuth 2.0, OpenID Connect and single sign-on. It ends with access control: roles, least privilege, Zero Trust, cloud accounts and secrets. Each short is a few animated, narrated cards with a quick quiz.",
  },
  web: {
    title: "Web App Security",
    seoTitle: "Web Application Security: Attacks and Defenses",
    description: "The common attacks on web apps and how to stop them, from TLS to threat modeling.",
    intro:
      "Learn the attacks that web apps face most and the defenses that stop them. The series starts with public key encryption, TLS and CORS, then walks through SQL injection, cross-site scripting, request forgery on both sides, IDOR, prompt injection and supply chain attacks. It ends with threat modeling, a way to find these risks before attackers do. Each short is a few animated, narrated cards with a quick quiz.",
  },
  rust: {
    title: "Rust",
    seoTitle: "Learn Rust for Blockchain Protocol Engineering",
    description: "Rust for protocol engineering, from ownership to a first pull request in a real client.",
    intro:
      "Learn the Rust programming language the way blockchain protocol teams use it. The series starts with ownership, borrowing and lifetimes, moves on to enums, errors, traits, iterators and crates, then covers async with tokio, serde and testing. It ends inside real codebases: alloy, reth, Lighthouse and Agave, and how to land a first pull request. Each short is a few animated, narrated cards with a quick quiz, and every code sample compiles.",
  },
} as const

export type PlaylistId = keyof typeof PLAYLISTS
export const PLAYLIST_IDS = Object.keys(PLAYLISTS) as [PlaylistId, ...PlaylistId[]]
