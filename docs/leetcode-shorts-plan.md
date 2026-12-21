# NeetCode 150 problem shorts: plan

Plan date: 2026-12-21. Phase 1, the **Coding Patterns** playlist (24 shorts), is done and live (`docs/leetcode-patterns-plan.md`). This file plans phase 2: one short per NeetCode 150 problem. All 75 Blind 75 problems are part of NeetCode 150, so this is one list of 150, with Blind 75 marked.
Problem list: the neetcode.io roadmap, read from `.problemSiteData.json` in github.com/neetcode-gh/leetcode on 2026-12-20.

The builder instructions are in `docs/problems-builder-brief.md`.

---

## 0. Decisions

| Decision | Status |
|---|---|
| Grouping | **Agreed (2026-12-21):** problems are ordered by the 24 Coding Patterns, not by NeetCode's data-structure categories. Four extra groups hold problems no pattern covers: Hashing, Graphs, Matrix and Math, and Design. Cyclic Sort has no NeetCode 150 problem. **Changed 2026-12-21: all problem shorts sit in one playlist, `neetcode-150`.** The groups below are only its order: a short's part is its row number in section 5, counted 1 to 150 across all groups, so unbuilt problems leave gaps. |
| Language | **Agreed:** Python 3.12, as in the pattern shorts. |
| Builders | **Agreed:** pilot on Opus 5.5 at high effort. After the template is approved, try Sonnet 5.5 at high effort on 2 or 3 shorts and compare. At most 5 builders at once. |
| Pilot | **Done, approved 2026-12-21:** Valid Palindrome, Container With Most Water and Coin Change. Their card shape is the template. |
| Where they live | **Decided 2026-12-21: the main `/shorts/` feed**, like the other series, with their playlists on `/shorts/`. No separate page, no drafts. |
| Release order | Recommended: Blind 75 first (wave 1), then the other 75 (wave 2). Part numbers are fixed below, so wave 2 fills the gaps without renumbering. |
| Dates | Recommended: each short is dated the day it is built, in part order, 10 minutes apart. No future dates. Music continues the rotation in date order. |

---

## 1. The shape of a problem short

Animation is the main thing: each short *shows* the problem and the solution step by step. Quality and understanding matter more than card count. Expect about 12 to 16 cards for an easy problem and 15 to 22 for a medium or hard one.

| Stage | Cards | What the card does |
|---|---|---|
| Cover | 1 | Problem name. The intro gives the task in one plain sentence. The figure shows an example input and its answer. **No technique is named.** |
| The problem | 1 to 2 | The task in our own words, with an animated example solved by hand. Our own numbers, not LeetCode's. |
| The rules | 1 | Only the constraints that change the solution (input size, sorted or not, duplicates, negatives, empty input) and what they imply ("up to 100,000 numbers, so checking every pair is too slow"). |
| Think first | 1 to 2 | Question titles that nudge without answering, then a mid-deck quiz ("Think before you tap.") that tests the nudge, not the answer. |
| The obvious way | 2 to 3 | The plain solution a beginner would write, animated, then its cost. The cost card names the exact work that repeats. |
| The key idea | 1 | The one observation that removes that repeated work. **This is the first card that names the pattern**, and it points to the pattern short ("This is the Two Pointers pattern from Coding Patterns, Part 1"). |
| Why it works | 0 to 2 | Why the shortcut never misses the answer, when that is not obvious (Container With Most Water: why moving the shorter line is safe). |
| The walk | 1 to 3 | The better solution, animated step by step on the example and synced to the narration. The heart of the short. |
| Better rungs | as needed | When a problem has a real middle step (Coin Change: recursion, then memoised, then a table), each rung gets its idea, a walk and its cost. |
| Code | 1 to 2 | The tested code. When it is long, an overview: the key lines, or the steps in words. |
| Cost | 1 | Old against new, with bars at the real input size. |
| Watch out | 0 to 1 | The bug people usually write. |
| Quiz and recap | 2 | Three questions (why the obvious way is slow, the key idea, an edge case), then three points and a reusable rule. |

**No spoilers.** The cover, the intro and every card before "The key idea" never name the technique or the data structure of the answer. The playlist name gives the pattern away, which is accepted (the NeetCode roadmap does the same).

**Ladder rules.** Every rung is a real solution that passes the tests; slow is fine, strawmen are not. Each rung's cost card names exactly what the next rung fixes.

**Overlap with the pattern shorts.** A problem short reads its pattern short first and uses different example numbers. It does not reteach the pattern: one card recalls it and points to it.

---

## 2. Correctness and sources

- **Files:** `scripts/problems/<slug>/` holds `solution.py` (every rung as its own function), `test_solution.py` and `figures.py`, as in `scripts/patterns/`.
- **Tests:** the official LeetCode examples as fixed cases, our own examples, the edge cases from "The rules", the exact trace each walk shows, and at least 1,000 random cases comparing every rung with the brute force.
- **The statement** is read from LeetCode's public GraphQL endpoint (the problem page itself returns 403 to scripts), so the builder checks its reading of the problem against the official text and constraints. A misread problem would still pass a test against our own brute force, which is why the official examples are fixed test cases.
- **Sources on every short:** the LeetCode problem page, the neetcode.io problem page, the pattern short, and a reference for any named algorithm (cp-algorithms, Wikipedia, USACO Guide).
- **Originality:** problem statements are paraphrased, examples use our own numbers, and NeetCode's code, drawings and explanations are not reused.
- **Premium problems** (Meeting Rooms, Meeting Rooms II, Alien Dictionary, Graph Valid Tree, Number of Connected Components, Walls and Gates, Encode and Decode Strings) link neetcode.io's free version.

---

## 3. Site structure

- **Slugs:** `lc-<leetcode-slug>`, for example `lc-coin-change`. No slug collides with an existing short.
- **Playlists:** one per group below, id `lc-<group>`. The schema allows one playlist per short, so Blind 75 is the tag `blind-75`. Every problem short is tagged `algorithms`, `interviews` and `leetcode`.
- **Part numbers** are fixed now, in teaching order (easy to hard, and building on each other). Gaps are fine: the player sorts by part and the label shows the part number.

---

## 4. Phases

| Phase | What | Shorts | How |
|---|---|---|---|
| Pilot | Valid Palindrome, Container With Most Water, Coin Change. The owner reviews them, and the template is fixed. | 3 | 3 builders, Opus high, reviewed by the lead, kept local |
| Wave 1 | The other 72 Blind 75 problems, in pattern order | 72 | at most 5 builders at once, each short pushed when built |
| Wave 2 | The other 75 problems, filling the part-number gaps | 75 | same |

---

## 5. All 150 problems, by playlist and part

Groups follow the 24 Coding Patterns. Where a problem fits two patterns, it is listed under its main one, and its short names the other. "Blind 75: yes" marks wave 1.

### Hashing Problems (playlist `lc-hashing`: 7 problems, 5 in Blind 75; no pattern short; the short teaches its own idea)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 217 | Contains Duplicate | Easy | yes | `lc-contains-duplicate` |
| 2 | 242 | Valid Anagram | Easy | yes | `lc-valid-anagram` |
| 3 | 1 | Two Sum | Easy | yes | `lc-two-sum` |
| 4 | 49 | Group Anagrams | Medium | yes | `lc-group-anagrams` |
| 5 | 36 | Valid Sudoku | Medium |  | `lc-valid-sudoku` |
| 6 | 128 | Longest Consecutive Sequence | Medium | yes | `lc-longest-consecutive-sequence` |
| 7 | 138 | Copy List With Random Pointer | Medium |  | `lc-copy-list-with-random-pointer` |

### Two Pointers Problems (playlist `lc-two-pointers`: 6 problems, 4 in Blind 75; pattern short: Part 1, Two Pointers)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 125 | Valid Palindrome | Easy | yes | `lc-valid-palindrome` |
| 2 | 167 | Two Sum II Input Array Is Sorted | Medium |  | `lc-two-sum-ii-input-array-is-sorted` |
| 3 | 15 | 3Sum | Medium | yes | `lc-3sum` |
| 4 | 11 | Container With Most Water | Medium | yes | `lc-container-with-most-water` |
| 5 | 19 | Remove Nth Node From End of List | Medium | yes | `lc-remove-nth-node-from-end-of-list` |
| 6 | 42 | Trapping Rain Water | Hard |  | `lc-trapping-rain-water` |

### Island (Matrix Traversal) Problems (playlist `lc-island-matrix`: 6 problems, 2 in Blind 75; pattern short: Part 2, Island (Matrix Traversal))

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 200 | Number of Islands | Medium | yes | `lc-number-of-islands` |
| 2 | 695 | Max Area of Island | Medium |  | `lc-max-area-of-island` |
| 3 | 994 | Rotting Oranges | Medium |  | `lc-rotting-oranges` |
| 4 | 286 | Walls and Gates | Medium |  | `lc-walls-and-gates` |
| 5 | 130 | Surrounded Regions | Medium |  | `lc-surrounded-regions` |
| 6 | 417 | Pacific Atlantic Water Flow | Medium | yes | `lc-pacific-atlantic-water-flow` |

### Fast and Slow Pointers Problems (playlist `lc-fast-slow-pointers`: 3 problems, 1 in Blind 75; pattern short: Part 3, Fast and Slow Pointers)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 141 | Linked List Cycle | Easy | yes | `lc-linked-list-cycle` |
| 2 | 202 | Happy Number | Easy |  | `lc-happy-number` |
| 3 | 287 | Find the Duplicate Number | Medium |  | `lc-find-the-duplicate-number` |

### Sliding Window Problems (playlist `lc-sliding-window`: 6 problems, 4 in Blind 75; pattern short: Part 4, Sliding Window)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 121 | Best Time to Buy and Sell Stock | Easy | yes | `lc-best-time-to-buy-and-sell-stock` |
| 2 | 3 | Longest Substring Without Repeating Characters | Medium | yes | `lc-longest-substring-without-repeating-characters` |
| 3 | 424 | Longest Repeating Character Replacement | Medium | yes | `lc-longest-repeating-character-replacement` |
| 4 | 567 | Permutation in String | Medium |  | `lc-permutation-in-string` |
| 5 | 76 | Minimum Window Substring | Hard | yes | `lc-minimum-window-substring` |
| 6 | 239 | Sliding Window Maximum | Hard |  | `lc-sliding-window-maximum` |

### Merge Intervals Problems (playlist `lc-merge-intervals`: 6 problems, 5 in Blind 75; pattern short: Part 5, Merge Intervals)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 252 | Meeting Rooms | Easy | yes | `lc-meeting-rooms` |
| 2 | 56 | Merge Intervals | Medium | yes | `lc-merge-intervals` |
| 3 | 57 | Insert Interval | Medium | yes | `lc-insert-interval` |
| 4 | 435 | Non Overlapping Intervals | Medium | yes | `lc-non-overlapping-intervals` |
| 5 | 253 | Meeting Rooms II | Medium | yes | `lc-meeting-rooms-ii` |
| 6 | 1851 | Minimum Interval to Include Each Query | Hard |  | `lc-minimum-interval-to-include-each-query` |

### Linked List Reversal Problems (playlist `lc-linked-list-reversal`: 3 problems, 2 in Blind 75; pattern short: Part 7, In-place Reversal of a Linked List)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 206 | Reverse Linked List | Easy | yes | `lc-reverse-linked-list` |
| 2 | 143 | Reorder List | Medium | yes | `lc-reorder-list` |
| 3 | 25 | Reverse Nodes in K Group | Hard |  | `lc-reverse-nodes-in-k-group` |

### Tree Breadth-First Search Problems (playlist `lc-tree-bfs`: 2 problems, 1 in Blind 75; pattern short: Part 8, Tree Breadth-First Search)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 102 | Binary Tree Level Order Traversal | Medium | yes | `lc-binary-tree-level-order-traversal` |
| 2 | 199 | Binary Tree Right Side View | Medium |  | `lc-binary-tree-right-side-view` |

### Tree Depth-First Search Problems (playlist `lc-tree-dfs`: 13 problems, 10 in Blind 75; pattern short: Part 9, Tree Depth-First Search)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 226 | Invert Binary Tree | Easy | yes | `lc-invert-binary-tree` |
| 2 | 104 | Maximum Depth of Binary Tree | Easy | yes | `lc-maximum-depth-of-binary-tree` |
| 3 | 100 | Same Tree | Easy | yes | `lc-same-tree` |
| 4 | 572 | Subtree of Another Tree | Easy | yes | `lc-subtree-of-another-tree` |
| 5 | 110 | Balanced Binary Tree | Easy |  | `lc-balanced-binary-tree` |
| 6 | 543 | Diameter of Binary Tree | Easy |  | `lc-diameter-of-binary-tree` |
| 7 | 235 | Lowest Common Ancestor of a Binary Search Tree | Medium | yes | `lc-lowest-common-ancestor-of-a-binary-search-tree` |
| 8 | 1448 | Count Good Nodes in Binary Tree | Medium |  | `lc-count-good-nodes-in-binary-tree` |
| 9 | 98 | Validate Binary Search Tree | Medium | yes | `lc-validate-binary-search-tree` |
| 10 | 230 | Kth Smallest Element in a BST | Medium | yes | `lc-kth-smallest-element-in-a-bst` |
| 11 | 105 | Construct Binary Tree from Preorder and Inorder Traversal | Medium | yes | `lc-construct-binary-tree-from-preorder-and-inorder-traversal` |
| 12 | 124 | Binary Tree Maximum Path Sum | Hard | yes | `lc-binary-tree-maximum-path-sum` |
| 13 | 297 | Serialize and Deserialize Binary Tree | Hard | yes | `lc-serialize-and-deserialize-binary-tree` |

### Two Heaps Problems (playlist `lc-two-heaps`: 1 problems, 1 in Blind 75; pattern short: Part 10, Two Heaps)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 295 | Find Median From Data Stream | Hard | yes | `lc-find-median-from-data-stream` |

### Subsets Problems (playlist `lc-subsets`: 3 problems, 0 in Blind 75; pattern short: Part 11, Subsets)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 78 | Subsets | Medium |  | `lc-subsets` |
| 2 | 90 | Subsets II | Medium |  | `lc-subsets-ii` |
| 3 | 46 | Permutations | Medium |  | `lc-permutations` |

### Binary Search Problems (playlist `lc-binary-search`: 7 problems, 2 in Blind 75; pattern short: Part 12, Modified Binary Search)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 704 | Binary Search | Easy |  | `lc-binary-search` |
| 2 | 74 | Search a 2D Matrix | Medium |  | `lc-search-a-2d-matrix` |
| 3 | 875 | Koko Eating Bananas | Medium |  | `lc-koko-eating-bananas` |
| 4 | 153 | Find Minimum in Rotated Sorted Array | Medium | yes | `lc-find-minimum-in-rotated-sorted-array` |
| 5 | 33 | Search in Rotated Sorted Array | Medium | yes | `lc-search-in-rotated-sorted-array` |
| 6 | 981 | Time Based Key Value Store | Medium |  | `lc-time-based-key-value-store` |
| 7 | 4 | Median of Two Sorted Arrays | Hard |  | `lc-median-of-two-sorted-arrays` |

### Bit Manipulation Problems (playlist `lc-bit-manipulation`: 6 problems, 5 in Blind 75; pattern short: Part 13, Bitwise XOR)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 136 | Single Number | Easy |  | `lc-single-number` |
| 2 | 191 | Number of 1 Bits | Easy | yes | `lc-number-of-1-bits` |
| 3 | 338 | Counting Bits | Easy | yes | `lc-counting-bits` |
| 4 | 190 | Reverse Bits | Easy | yes | `lc-reverse-bits` |
| 5 | 268 | Missing Number | Easy | yes | `lc-missing-number` |
| 6 | 371 | Sum of Two Integers | Medium | yes | `lc-sum-of-two-integers` |

### Top K Elements Problems (playlist `lc-top-k-elements`: 6 problems, 1 in Blind 75; pattern short: Part 14, Top K Elements)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 703 | Kth Largest Element in a Stream | Easy |  | `lc-kth-largest-element-in-a-stream` |
| 2 | 1046 | Last Stone Weight | Easy |  | `lc-last-stone-weight` |
| 3 | 973 | K Closest Points to Origin | Medium |  | `lc-k-closest-points-to-origin` |
| 4 | 215 | Kth Largest Element in an Array | Medium |  | `lc-kth-largest-element-in-an-array` |
| 5 | 347 | Top K Frequent Elements | Medium | yes | `lc-top-k-frequent-elements` |
| 6 | 621 | Task Scheduler | Medium |  | `lc-task-scheduler` |

### K-way Merge Problems (playlist `lc-k-way-merge`: 2 problems, 2 in Blind 75; pattern short: Part 15, K-way Merge)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 21 | Merge Two Sorted Lists | Easy | yes | `lc-merge-two-sorted-lists` |
| 2 | 23 | Merge K Sorted Lists | Hard | yes | `lc-merge-k-sorted-lists` |

### Topological Sort Problems (playlist `lc-topological-sort`: 3 problems, 2 in Blind 75; pattern short: Part 16, Topological Sort)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 207 | Course Schedule | Medium | yes | `lc-course-schedule` |
| 2 | 210 | Course Schedule II | Medium |  | `lc-course-schedule-ii` |
| 3 | 269 | Alien Dictionary | Hard | yes | `lc-alien-dictionary` |

### Trie Problems (playlist `lc-trie`: 3 problems, 3 in Blind 75; pattern short: Part 17, Trie)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 208 | Implement Trie Prefix Tree | Medium | yes | `lc-implement-trie-prefix-tree` |
| 2 | 211 | Design Add and Search Words Data Structure | Medium | yes | `lc-design-add-and-search-words-data-structure` |
| 3 | 212 | Word Search II | Hard | yes | `lc-word-search-ii` |

### Backtracking Problems (playlist `lc-backtracking`: 7 problems, 2 in Blind 75; pattern short: Part 18, Backtracking)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 22 | Generate Parentheses | Medium |  | `lc-generate-parentheses` |
| 2 | 39 | Combination Sum | Medium | yes | `lc-combination-sum` |
| 3 | 40 | Combination Sum II | Medium |  | `lc-combination-sum-ii` |
| 4 | 17 | Letter Combinations of a Phone Number | Medium |  | `lc-letter-combinations-of-a-phone-number` |
| 5 | 79 | Word Search | Medium | yes | `lc-word-search` |
| 6 | 131 | Palindrome Partitioning | Medium |  | `lc-palindrome-partitioning` |
| 7 | 51 | N Queens | Hard |  | `lc-n-queens` |

### Stack Problems (playlist `lc-stack`: 5 problems, 1 in Blind 75; pattern short: Part 19, Monotonic Stack)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 20 | Valid Parentheses | Easy | yes | `lc-valid-parentheses` |
| 2 | 150 | Evaluate Reverse Polish Notation | Medium |  | `lc-evaluate-reverse-polish-notation` |
| 3 | 739 | Daily Temperatures | Medium |  | `lc-daily-temperatures` |
| 4 | 853 | Car Fleet | Medium |  | `lc-car-fleet` |
| 5 | 84 | Largest Rectangle in Histogram | Hard |  | `lc-largest-rectangle-in-histogram` |

### Knapsack Problems (playlist `lc-knapsack`: 4 problems, 1 in Blind 75; pattern short: Part 20, 0/1 Knapsack)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 416 | Partition Equal Subset Sum | Medium |  | `lc-partition-equal-subset-sum` |
| 2 | 494 | Target Sum | Medium |  | `lc-target-sum` |
| 3 | 322 | Coin Change | Medium | yes | `lc-coin-change` |
| 4 | 518 | Coin Change II | Medium |  | `lc-coin-change-ii` |

### Prefix Sum Problems (playlist `lc-prefix-sum`: 1 problems, 1 in Blind 75; pattern short: Part 21, Prefix Sum)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 238 | Product of Array Except Self | Medium | yes | `lc-product-of-array-except-self` |

### Greedy Problems (playlist `lc-greedy`: 8 problems, 2 in Blind 75; pattern short: Part 22, Greedy)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 53 | Maximum Subarray | Medium | yes | `lc-maximum-subarray` |
| 2 | 55 | Jump Game | Medium | yes | `lc-jump-game` |
| 3 | 45 | Jump Game II | Medium |  | `lc-jump-game-ii` |
| 4 | 134 | Gas Station | Medium |  | `lc-gas-station` |
| 5 | 846 | Hand of Straights | Medium |  | `lc-hand-of-straights` |
| 6 | 1899 | Merge Triplets to Form Target Triplet | Medium |  | `lc-merge-triplets-to-form-target-triplet` |
| 7 | 763 | Partition Labels | Medium |  | `lc-partition-labels` |
| 8 | 678 | Valid Parenthesis String | Medium |  | `lc-valid-parenthesis-string` |

### Union-Find Problems (playlist `lc-union-find`: 3 problems, 2 in Blind 75; pattern short: Part 23, Union-Find)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 261 | Graph Valid Tree | Medium | yes | `lc-graph-valid-tree` |
| 2 | 323 | Number of Connected Components in an Undirected Graph | Medium | yes | `lc-number-of-connected-components-in-an-undirected-graph` |
| 3 | 684 | Redundant Connection | Medium |  | `lc-redundant-connection` |

### Dynamic Programming Problems (playlist `lc-dynamic-programming`: 19 problems, 11 in Blind 75; pattern short: Part 24, Dynamic Programming)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 70 | Climbing Stairs | Easy | yes | `lc-climbing-stairs` |
| 2 | 746 | Min Cost Climbing Stairs | Easy |  | `lc-min-cost-climbing-stairs` |
| 3 | 198 | House Robber | Medium | yes | `lc-house-robber` |
| 4 | 213 | House Robber II | Medium | yes | `lc-house-robber-ii` |
| 5 | 5 | Longest Palindromic Substring | Medium | yes | `lc-longest-palindromic-substring` |
| 6 | 647 | Palindromic Substrings | Medium | yes | `lc-palindromic-substrings` |
| 7 | 91 | Decode Ways | Medium | yes | `lc-decode-ways` |
| 8 | 152 | Maximum Product Subarray | Medium | yes | `lc-maximum-product-subarray` |
| 9 | 139 | Word Break | Medium | yes | `lc-word-break` |
| 10 | 300 | Longest Increasing Subsequence | Medium | yes | `lc-longest-increasing-subsequence` |
| 11 | 62 | Unique Paths | Medium | yes | `lc-unique-paths` |
| 12 | 1143 | Longest Common Subsequence | Medium | yes | `lc-longest-common-subsequence` |
| 13 | 309 | Best Time to Buy and Sell Stock with Cooldown | Medium |  | `lc-best-time-to-buy-and-sell-stock-with-cooldown` |
| 14 | 97 | Interleaving String | Medium |  | `lc-interleaving-string` |
| 15 | 329 | Longest Increasing Path in a Matrix | Hard |  | `lc-longest-increasing-path-in-a-matrix` |
| 16 | 115 | Distinct Subsequences | Hard |  | `lc-distinct-subsequences` |
| 17 | 72 | Edit Distance | Medium |  | `lc-edit-distance` |
| 18 | 312 | Burst Balloons | Hard |  | `lc-burst-balloons` |
| 19 | 10 | Regular Expression Matching | Hard |  | `lc-regular-expression-matching` |

### Graph Problems (playlist `lc-graphs`: 7 problems, 1 in Blind 75; no pattern short; the short teaches its own idea)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 133 | Clone Graph | Medium | yes | `lc-clone-graph` |
| 2 | 127 | Word Ladder | Hard |  | `lc-word-ladder` |
| 3 | 743 | Network Delay Time | Medium |  | `lc-network-delay-time` |
| 4 | 1584 | Min Cost to Connect All Points | Medium |  | `lc-min-cost-to-connect-all-points` |
| 5 | 778 | Swim in Rising Water | Hard |  | `lc-swim-in-rising-water` |
| 6 | 787 | Cheapest Flights Within K Stops | Medium |  | `lc-cheapest-flights-within-k-stops` |
| 7 | 332 | Reconstruct Itinerary | Hard |  | `lc-reconstruct-itinerary` |

### Matrix and Math Problems (playlist `lc-matrix-math`: 8 problems, 3 in Blind 75; no pattern short; the short teaches its own idea)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 48 | Rotate Image | Medium | yes | `lc-rotate-image` |
| 2 | 54 | Spiral Matrix | Medium | yes | `lc-spiral-matrix` |
| 3 | 73 | Set Matrix Zeroes | Medium | yes | `lc-set-matrix-zeroes` |
| 4 | 66 | Plus One | Easy |  | `lc-plus-one` |
| 5 | 7 | Reverse Integer | Medium |  | `lc-reverse-integer` |
| 6 | 2 | Add Two Numbers | Medium |  | `lc-add-two-numbers` |
| 7 | 50 | Pow(x, n) | Medium |  | `lc-powx-n` |
| 8 | 43 | Multiply Strings | Medium |  | `lc-multiply-strings` |

### Design Problems (playlist `lc-design`: 5 problems, 1 in Blind 75; no pattern short; the short teaches its own idea)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 155 | Min Stack | Medium |  | `lc-min-stack` |
| 2 | 271 | Encode and Decode Strings | Medium | yes | `lc-encode-and-decode-strings` |
| 3 | 146 | LRU Cache | Medium |  | `lc-lru-cache` |
| 4 | 355 | Design Twitter | Medium |  | `lc-design-twitter` |
| 5 | 2013 | Detect Squares | Medium |  | `lc-detect-squares` |
