# Coding Patterns playlist: shorts plan

Plan date: 2026-12-20. Playlist id `patterns` ("Coding Patterns"), registered in `src/lib/playlists.ts`.
The owner chose on 2026-12-20: the general coding interview problem-solving patterns, the well-known 20 ("20 Essential Coding Patterns", by the author of Grokking the Coding Interview) plus 4 more. **One short at a time:** each is reviewed by the owner before the next. **Part 1, Two Pointers, is the template.**

**Priorities (owner):** quality and understanding over card count. The animation carries the explanation of the problem and of the solution. When the code is long, show an overview of the solution instead of every line.

## The 24 patterns

| Part | Pattern | Slug | Status |
|---|---|---|---|
| 1 | Two Pointers | `two-pointers` | Published 2026-12-20 (template) |
| 2 | Island (Matrix Traversal) | `island-matrix` | Built 2026-12-20 by a parallel builder, 17 cards |
| 3 | Fast and Slow Pointers | `fast-slow-pointers` | Built 2026-12-20 by a parallel builder, 18 cards |
| 4 | Sliding Window | `sliding-window` | Built 2026-12-20 by a parallel builder, 18 cards |
| 5 | Merge Intervals | `merge-intervals` | Built 2026-12-20 by a parallel builder, 18 cards |
| 6 | Cyclic Sort | `cyclic-sort` | Built 2026-12-20 by a parallel builder, 19 cards |
| 7 | In-place Reversal of a Linked List | `linked-list-reversal` | Published 2026-12-20, 18 cards |
| 8 | Tree Breadth-First Search | `tree-bfs` | Published 2026-12-20, 18 cards |
| 9 | Tree Depth-First Search | `tree-dfs` | Published 2026-12-20, 18 cards |
| 10 | Two Heaps | `two-heaps` | Published 2026-12-20, 22 cards |
| 11 | Subsets | `subsets` | Published 2026-12-20, 19 cards |
| 12 | Modified Binary Search | `binary-search` | Published 2026-12-20, 20 cards |
| 13 | Bitwise XOR | `bitwise-xor` | Published 2026-12-20, 20 cards |
| 14 | Top K Elements | `top-k-elements` | Published 2026-12-20, 19 cards |
| 15 | K-way Merge | `k-way-merge` | Published 2026-12-20, 18 cards |
| 16 | Topological Sort | `topological-sort` | Published 2026-12-20, 19 cards |
| 17 | Trie | `trie` | Published 2026-12-20, 20 cards |
| 18 | Backtracking | `backtracking` | Published 2026-12-20, 22 cards |
| 19 | Monotonic Stack | `monotonic-stack` | Published 2026-12-20, 21 cards |
| 20 | 0/1 Knapsack (Dynamic Programming) | `knapsack` | Published 2026-12-20, 22 cards |
| 21 | Prefix Sum | `prefix-sum` | Published 2026-12-20, 22 cards |
| 22 | Greedy | `greedy` | Published 2026-12-20, 21 cards |
| 23 | Union-Find | `union-find` | Published 2026-12-20, 22 cards |
| 24 | Dynamic Programming | `dynamic-programming` | Published 2026-12-20, 23 cards |

The order may change after review. The NeetCode 150 problems come after this playlist (`docs/leetcode-shorts-plan.md`).

## The shape of a pattern short (from Part 1)

1. **The problem:** one small, concrete example question, using our own numbers.
2. **The obvious way**, and why it is slow (the step count at n = 100,000).
3. **Think first:** a question-title card with a nudge, then a mid-deck quiz card ("Think before you tap.").
4. **The idea**, then **why it works**, one card per rule, each animated on the example.
5. **The walk:** one animated figure with the whole algorithm on the example. Pointers step with nested `move` groups, values swap with `out` and `fade`, and the steps are **synced to the narration's word timings** (`public/shorts/<slug>/audio/manifest.json`).
6. **The cost**, with bars drawn to scale.
7. **The code:** the tested template. Code that is too long becomes an overview.
8. **A second shape** of the pattern, with its own walk animation, then its code.
9. **Where it shows up**, then **spot it** (the signals, plus the one question the pattern asks).
10. Quiz (3 questions) and recap.

## How a short is made

Parts 2 to 6 were built by five parallel builders following `docs/patterns-builder-brief.md`, with one shared dev server and the lead doing the final review, build and share images.


- `scripts/patterns/<slug>/`: the template code (`<name>.py`), its pytest tests (examples, edge cases, and a random comparison with brute force), and `figures.py`, which writes every figure into `src/components/shorts/figures/<slug>/` (`python3 -I figures.py <dir>`).
- The code figures are checked line by line against the tested file.
- Narrate, then set the walk timings from the manifest, regenerate the figures, and rebuild.
- Check every card at 360×640, including timed frames of the walk figures, and run the overflow check.
- Make the share image with `npm run og:shorts -- <slug>`.

## Sources used so far

- Part 1: USACO Guide "Two Pointers"; "20 Essential Coding Patterns to Ace Your Next Coding Interview" (DEV); Python wiki "TimeComplexity".
- Pattern list: dev.to/arslan_ah/20-essential-coding-patterns-to-ace-your-next-coding-interview-32a3; hackernoon.com "14 Patterns to Ace Any Coding Interview Question".
