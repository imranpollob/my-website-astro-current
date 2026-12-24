// Shorts playlists: series of shorts watched in order. A short joins one with
// `playlist: { id, part }` in its YAML. Playlists show first on /shorts/, in this order.
export const PLAYLISTS = {
  go: {
    title: "Go",
    // Page title of /shorts/playlists/go/ (the part count is added after it).
    seoTitle: "Learn Go for Blockchain Infrastructure",
    description: "Go for blockchain infrastructure, from the first build to a full service.",
  },
  identity: {
    title: "Identity and Access",
    seoTitle: "Learn Authentication and Access Control",
    description: "How apps know who you are and decide what you may do, from passwords to cloud permissions.",
  },
  web: {
    title: "Web App Security",
    seoTitle: "Web Application Security: Attacks and Defenses",
    description: "The common attacks on web apps and how to stop them, from TLS to threat modeling.",
  },
  rust: {
    title: "Rust",
    seoTitle: "Learn Rust for Blockchain Protocol Engineering",
    description: "Rust for protocol engineering, from ownership to a first pull request in a real client.",
  },
  blockchain: {
    title: "Blockchain",
    seoTitle: "Blockchain Concepts Explained: From Hashes to Rollups",
    description: "How blockchains really work, from hashes and blocks to consensus, rollups and bridges, one idea at a time.",
  },
  "system-design": {
    title: "System Design",
    seoTitle: "System Design for Blockchain and Payments Engineers",
    description: "How to design real systems, from caches and queues to exchanges, wallets and rollups, one design at a time.",
  },
  "distributed-systems": {
    title: "Distributed Systems",
    seoTitle: "Distributed Systems for Blockchain Engineers",
    description: "Timeouts, retries, clocks, replication, quorums and consensus, each taught through a real blockchain system.",
  },
  databases: {
    title: "Databases and Storage",
    seoTitle: "Database Internals for Blockchain Engineers",
    description: "How a database engine really works, from pages and B-trees to logs, LSM trees, locks and query plans, taught through nodes and indexers.",
  },
  "systems-performance": {
    title: "Linux and Performance",
    seoTitle: "Linux and Performance for Blockchain Engineers",
    description: "What the operating system does under a running service, and where time and memory go, taught through nodes and validators.",
  },
  cryptography: {
    title: "Applied Cryptography",
    seoTitle: "Applied Cryptography for Wallet and Custody Engineers",
    description: "The cryptography wallets, exchanges and custody services use every day, from authenticated encryption to MPC signing.",
  },
  solana: {
    title: "Solana for Backend Engineers",
    seoTitle: "Solana for Backend Engineers: Accounts, Fees and Finality",
    description: "What a backend engineer must do differently to watch deposits, send payments and read data on Solana.",
  },
  "smart-accounts": {
    title: "Wallets and Smart Accounts",
    seoTitle: "Account Abstraction for Wallet Engineers: ERC-4337 and EIP-7702",
    description: "How smart accounts work, from contracts that sign to ERC-4337, paymasters, session keys, EIP-7702 and recovery.",
  },
  tokenization: {
    title: "Tokenization at Banks",
    seoTitle: "Tokenization for Engineers: Tokenized Deposits, DvP and Private Ledgers",
    description: "How banks put money and securities on ledgers, from tokenized deposits and transfer rules to atomic settlement.",
  },
  solidity: {
    title: "Solidity",
    seoTitle: "Learn Solidity for Smart Contracts and Security",
    description: "Solidity for engineers, from reading contracts and their events to testing them and finding the bugs.",
  },
  patterns: {
    title: "Coding Patterns",
    seoTitle: "Coding Interview Patterns: How to Solve Problems",
    description: "The problem-solving patterns behind coding interview questions, one at a time, with the reasoning and tested code.",
  },
  // Every NeetCode 150 problem short, one part each, in the order of
  // docs/leetcode-shorts-plan.md section 5 (grouped by pattern). Unbuilt problems leave gaps.
  "neetcode-150": {
    title: "NeetCode 150",
    seoTitle: "NeetCode 150 Problems, Solved Step by Step",
    description: "Every NeetCode 150 problem in one list, grouped by pattern, each from the obvious way to the fast one.",
  },
} as const

export type PlaylistId = keyof typeof PLAYLISTS
export const PLAYLIST_IDS = Object.keys(PLAYLISTS) as [PlaylistId, ...PlaylistId[]]

/** How /shorts/ groups the playlists, in display order. Every playlist id appears exactly once. */
export const PLAYLIST_GROUPS: { title: string; ids: PlaylistId[] }[] = [
  { title: "Blockchain and Web3", ids: ["blockchain", "solidity", "smart-accounts", "solana", "tokenization"] },
  { title: "Systems", ids: ["system-design", "distributed-systems", "databases", "systems-performance"] },
  { title: "Security and Cryptography", ids: ["cryptography", "identity", "web"] },
  { title: "Languages", ids: ["go", "rust"] },
  { title: "Coding interviews", ids: ["patterns", "neetcode-150"] },
]
