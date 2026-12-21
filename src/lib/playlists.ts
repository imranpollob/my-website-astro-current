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
  // A listing playlist: it has no parts of its own. It gathers every short in the playlists
  // whose id starts with `collects`, in the order those playlists appear here, then by part.
  "neetcode-150": {
    title: "NeetCode 150",
    seoTitle: "NeetCode 150 Problems, Solved Step by Step",
    description: "Every NeetCode 150 problem in one list, grouped by pattern, each from the obvious way to the fast one.",
    collects: "lc-",
  },
  // NeetCode 150 problem playlists, one per pattern (docs/leetcode-shorts-plan.md, section 5).
  "lc-hashing": {
    title: "Hashing Problems",
    seoTitle: "Hashing Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with hash maps and sets, from the obvious way to the fast one.",
  },
  "lc-two-pointers": {
    title: "Two Pointers Problems",
    seoTitle: "Two Pointers Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with two pointers, from the obvious way to the fast one.",
  },
  "lc-island-matrix": {
    title: "Island (Matrix Traversal) Problems",
    seoTitle: "Island (Matrix Traversal) Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with grid flood fill, from the obvious way to the fast one.",
  },
  "lc-fast-slow-pointers": {
    title: "Fast and Slow Pointers Problems",
    seoTitle: "Fast and Slow Pointers Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with fast and slow pointers, from the obvious way to the fast one.",
  },
  "lc-sliding-window": {
    title: "Sliding Window Problems",
    seoTitle: "Sliding Window Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with a sliding window, from the obvious way to the fast one.",
  },
  "lc-merge-intervals": {
    title: "Merge Intervals Problems",
    seoTitle: "Merge Intervals Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with sorting and merging intervals, from the obvious way to the fast one.",
  },
  "lc-linked-list-reversal": {
    title: "Linked List Reversal Problems",
    seoTitle: "Linked List Reversal Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with in-place linked list reversal, from the obvious way to the fast one.",
  },
  "lc-tree-bfs": {
    title: "Tree Breadth-First Search Problems",
    seoTitle: "Tree Breadth-First Search Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with breadth-first search on trees, from the obvious way to the fast one.",
  },
  "lc-tree-dfs": {
    title: "Tree Depth-First Search Problems",
    seoTitle: "Tree Depth-First Search Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with depth-first search on trees, from the obvious way to the fast one.",
  },
  "lc-two-heaps": {
    title: "Two Heaps Problems",
    seoTitle: "Two Heaps Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with two heaps, from the obvious way to the fast one.",
  },
  "lc-subsets": {
    title: "Subsets Problems",
    seoTitle: "Subsets Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved by building subsets, from the obvious way to the fast one.",
  },
  "lc-binary-search": {
    title: "Binary Search Problems",
    seoTitle: "Binary Search Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with binary search, from the obvious way to the fast one.",
  },
  "lc-bit-manipulation": {
    title: "Bit Manipulation Problems",
    seoTitle: "Bit Manipulation Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with bit manipulation, from the obvious way to the fast one.",
  },
  "lc-top-k-elements": {
    title: "Top K Elements Problems",
    seoTitle: "Top K Elements Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with a heap of the top k, from the obvious way to the fast one.",
  },
  "lc-k-way-merge": {
    title: "K-way Merge Problems",
    seoTitle: "K-way Merge Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with k-way merging, from the obvious way to the fast one.",
  },
  "lc-topological-sort": {
    title: "Topological Sort Problems",
    seoTitle: "Topological Sort Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with topological sort, from the obvious way to the fast one.",
  },
  "lc-trie": {
    title: "Trie Problems",
    seoTitle: "Trie Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with a trie, from the obvious way to the fast one.",
  },
  "lc-backtracking": {
    title: "Backtracking Problems",
    seoTitle: "Backtracking Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with backtracking, from the obvious way to the fast one.",
  },
  "lc-stack": {
    title: "Stack Problems",
    seoTitle: "Stack Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with a stack, from the obvious way to the fast one.",
  },
  "lc-knapsack": {
    title: "Knapsack Problems",
    seoTitle: "Knapsack Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with knapsack dynamic programming, from the obvious way to the fast one.",
  },
  "lc-prefix-sum": {
    title: "Prefix Sum Problems",
    seoTitle: "Prefix Sum Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with prefix sums, from the obvious way to the fast one.",
  },
  "lc-greedy": {
    title: "Greedy Problems",
    seoTitle: "Greedy Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with greedy choices, from the obvious way to the fast one.",
  },
  "lc-union-find": {
    title: "Union-Find Problems",
    seoTitle: "Union-Find Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with union-find, from the obvious way to the fast one.",
  },
  "lc-dynamic-programming": {
    title: "Dynamic Programming Problems",
    seoTitle: "Dynamic Programming Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with dynamic programming, from the obvious way to the fast one.",
  },
  "lc-graphs": {
    title: "Graph Problems",
    seoTitle: "Graph Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with graph searches, shortest paths and spanning trees, from the obvious way to the fast one.",
  },
  "lc-matrix-math": {
    title: "Matrix and Math Problems",
    seoTitle: "Matrix and Math Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with matrix walks and arithmetic, from the obvious way to the fast one.",
  },
  "lc-design": {
    title: "Design Problems",
    seoTitle: "Design Interview Problems, Solved Step by Step",
    description: "NeetCode 150 problems solved with data structures designed so every operation is fast, from the obvious way to the fast one.",
  },
} as const

export type PlaylistId = keyof typeof PLAYLISTS
export const PLAYLIST_IDS = Object.keys(PLAYLISTS) as [PlaylistId, ...PlaylistId[]]

/** The prefix of the playlists a listing playlist gathers, or undefined for an ordinary playlist. */
export const collectsPrefix = (id: PlaylistId): string | undefined =>
  "collects" in PLAYLISTS[id] ? (PLAYLISTS[id] as { collects: string }).collects : undefined

/** Playlists a short can be a part of: every playlist except the listing ones. */
export const PART_PLAYLIST_IDS = PLAYLIST_IDS.filter(id => !collectsPrefix(id)) as [PlaylistId, ...PlaylistId[]]
