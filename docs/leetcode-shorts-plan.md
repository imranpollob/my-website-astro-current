# LeetCode series: shorts plan (Blind 75 and NeetCode 150)

Plan date: 2026-12-20. **Draft.** The owner decided on 2026-12-20: **the Coding Patterns playlist comes first** (card plan in `docs/leetcode-patterns-plan.md`), **then the NeetCode 150 problems**. The other decisions in section 0 are still open.
Problem list: the neetcode.io roadmap, read from the site's data file in the NeetCode repo (`.problemSiteData.json` in github.com/neetcode-gh/leetcode) on 2026-12-20. It lists **150 problems in 18 patterns**. All 75 Blind 75 problems are in NeetCode 150, so the series has one list of 150, and Blind 75 is a marked subset of it.

This file is blueprint Step 2 for the whole series (`docs/shorts-blueprint.md`). It sets the rules every problem short follows and lists every problem with its playlist and part number. Card plans are written per short, starting with the pilot (section 7).

---

## 0. Decisions for the owner

Answer these before Phase 0. The recommended answer comes first.

| # | Decision | Recommended | Alternatives |
|---|---|---|---|
| 1 | **Format.** "Videos" is read as the site's tap-through narrated shorts. | Shorts on the site, built with the existing player, narration and music. | Real MP4 videos for YouTube. Possible later as an export: record each short in headless Chrome at 1080×1920 with its narration (phase 6). Not part of this plan's core. |
| 2 | **Code language.** | **Python 3.12.** It has the shortest code, so it fits the code-card limit of 9 lines of 40 characters. It is also the most common interview language. | Go or Rust, to tie in with those series. Their solutions run 1.5 to 2 times longer, so more of them need split code cards. |
| 3 | **Where the series lives.** 170 LeetCode shorts would outnumber the 80 existing ones about 2 to 1. The site is being repositioned for research jobs. | A separate section: a hub page at `/shorts/leetcode/` with the 19 playlists and a Blind 75 filter. These shorts stay out of the main `/shorts/` feed. This is a site change, so it is built only if you say yes. | Mix them into the main feed and the playlist list, like the other series. |
| 4 | **Dates.** The house rule is one short per day with no future dates. 170 shorts would need dates back to about March 2026. | Date each wave on its real release day. Space the shorts a minute apart in part order. With decision 3a they do not affect the main feed. | Backdate one per day before 2026-09-13. Or schedule one per day into the future, which needs a deploy schedule. |
| 5 | **Pattern primers.** | **Decided:** a separate Coding Patterns playlist (big O plus 18 patterns, 19 shorts), built first. | |
| 6 | **Release order of the problems** (after the patterns). | **Blind 75 first** (wave 1), then the other 75 (wave 2). Part numbers are fixed now, so wave 2 fills the gaps without renumbering. | Pattern by pattern, finishing each pattern's NeetCode 150 problems before the next. |
| 7 | **"Think first" pause.** In auto mode the player moves on 3 seconds after the narration ends. On a quiz card it waits 10 seconds. | Use a mid-deck quiz card as the "try it first" moment. The schema and player already allow this, so no code change is needed. Narration tells the viewer to pause. | A small player change: a `hold: true` card flag that stops auto-advance until a tap. |

---

## 1. The teaching arc of a problem short

Every problem short follows this order. It explains the problem, builds intuition without giving the answer away, starts with the plain solution, then improves it step by step to the best one.

| Stage | Cards | Label (small line, not narrated) | What the card does |
|---|---|---|---|
| Cover | 1 | | Problem name. The intro gives the task in one plain sentence. The figure shows an example input and its answer. **No technique is named.** |
| The problem | 1 | The problem | The task in our own words. Figure: input on the left, answer on the right. |
| Example | 1 | Example | One small example solved by hand, with the reason the answer is right. We use our own numbers, not LeetCode's. |
| What matters | 1 | The rules | Only the constraints that change the solution: input size, sorted or not, duplicates, negatives, empty input. Says what the size implies, for example "up to 100,000 numbers, so checking every pair is too slow". This teaches the viewer to read constraints as hints. |
| Think first | 1–2 | Think first | Guiding questions. **The title is a question**, for example "What number are you looking for?". The text nudges without answering, and ends with "Pause here and try it." |
| Try it | 0–1 | | An optional mid-deck quiz with one question that tests the nudge, not the answer, for example "With a target of 9, which number pairs with 7?". |
| Approach 1 | 2–3 | Approach 1: the obvious way | The plain idea a beginner would write: the idea with a figure, the code, then the cost. The cost card names the bottleneck ("the inner loop searches the whole list again"). |
| The turn | 1 | The key idea | The one observation that removes that bottleneck. It is phrased as the answer to the "Think first" question. |
| Approach 2 (and 3) | 3–4 each | Approach 2: … | The better idea, a trace on the example (at most 2 cards), the code, then the cost compared with the last approach. |
| Pitfall | 0–1 | Watch out | An optional card with the bug people usually write (off by one, reusing an element, forgetting the empty case). |
| Quick check | 1 | | A quiz with 3 questions: why approach 1 is slow, what the key idea is, and one edge case. |
| Recap | 1 | | Three points: the plain way and its cost, the key idea, and the final cost. The tagline is a rule the viewer can reuse, for example "Searching inside a loop? Trade memory for a hash map." |

**Card budget:** Easy 9–11, Medium 11–14, Hard 13–16. A ladder that needs more than 16 cards becomes two shorts ("Part 1: brute force to better", "Part 2: the best way"). The blueprint's 7 to 14 cards is raised to 16 for this series. At about 12 seconds of narration per card, a short runs 2 to 4 minutes.

**Ladder rules:**
- Every rung is a real solution a learner might write, and it passes the tests. Slow is fine. No strawmen.
- Each rung's cost card names exactly what the next rung fixes. That link is the "gradual" part.
- Most problems have 2 rungs. Some have 3 (for example sort first, then hash). DP problems have 4 (plain recursion, memoised, table, two variables).
- When the optimal solution is the brute force with pruning (most of backtracking), the ladder runs: draw the decision tree, then write the code, then prune or skip duplicates.

**Typical ladders by pattern.** This is a starting guess for each pattern. Every problem's real ladder is checked with tests before its card plan is written.

| Pattern | Typical ladder |
|---|---|
| Arrays & Hashing | nested loops → sort → hash map or set |
| Two Pointers | every pair → sort, then two pointers moving inward |
| Sliding Window | every subarray → a window that grows and shrinks |
| Stack | rescan for each item → a monotonic stack |
| Binary Search | scan every item → halve the range each step |
| Linked List | copy into an array → rewire pointers in place, or fast and slow pointers |
| Trees | recompute per node → one pass that returns more than one value |
| Tries | scan the whole word list → walk a trie |
| Heap | sort everything → keep a heap of size k |
| Backtracking | the decision tree → code → pruning and skipping duplicates |
| Graphs | depth-first or breadth-first search on the grid or graph; union-find where it fits |
| Advanced Graphs | the plain search → Dijkstra, Prim, topological sort or Bellman-Ford |
| 1-D DP | recursion → memoisation → table → two variables |
| 2-D DP | recursion → memoisation → grid table → one row |
| Greedy | try every option (recursion or DP) → why the greedy choice is safe |
| Intervals | compare every pair → sort by start and sweep once |
| Math & Geometry | an extra matrix → in place |
| Bit Manipulation | convert to a string or count → bit tricks |

**Design problems** have no brute force. Their arc is: the naive design, the operation that becomes slow, then the right structure. These are Min Stack, Encode and Decode Strings, Time Based Key Value Store, LRU Cache, Implement Trie, Design Add and Search Words, Kth Largest Element in a Stream, Design Twitter, Find Median from Data Stream, Detect Squares, and Serialize and Deserialize Binary Tree.

---

## 2. No spoilers (series rule)

- The cover, the summary, and every card before "The key idea" never name the technique or the data structure of the answer.
- The cover figure is also the feed thumbnail. It shows the problem (an example input and its answer), never the solution's structure.
- **Hint cards have question titles.** This breaks the blueprint's "the title states the point" rule on purpose. From "The key idea" onwards, titles state the point again.
- The playlist name gives away the pattern, as the NeetCode roadmap does too. This is accepted. A viewer who wants unlabelled practice can use the Blind 75 view on the hub, which mixes the patterns.

---

## 3. Text, figures and code

**Narrated text** follows the blueprint: short spoken sentences, no symbols, no brackets, no abbreviations.
- Complexity in words: "n squared steps" or "quadratic time", "linear time", "log n". Figures show `O(n²)`. Pronunciation rules are added as needed.
- Code is named in words: "the left pointer", "the seen map", "the answer list". Variable names in figures match these.
- Terms are spelled out every time they are said: "breadth-first search", "depth-first search", "dynamic programming".

**Figures.** Same palette, type and animation classes as the blueprint. Three conventions are added:
- **Traces.** One figure shows up to 5 steps as stacked rows that appear in order. The finished figure shows every step, so the reader can study it. At most 2 trace cards per approach.
- **Pointers and highlights.** Lime marks the current pointer, window or cell. Coral marks a conflict or rejection. Mid green marks cells already done.
- **Complexity compare.** On the cost card of approach 2 and later, two bars compare the old and new step counts at the real input size.

**Code cards.**
- Python 3.12, `class="code"` (Fira Code) at 14px, at most 40 characters a line and 9 lines a card. Code window and colours as in the blueprint (keywords Lime, names Lime-white, comments Muted, the bad line Coral).
- Longer code splits across 2 code cards ("1 of 2"). If it is longer still, the card shows the core function, summarises the helpers in a line, and links the full tested file.
- **Code is never retyped into a figure.** It is generated from the tested solution file (section 4), so the figure always shows exactly the code that passed.

**Figure kit (Phase 0).** About 1,900 figures would be drawn by hand otherwise. A generator, `scripts/leetcode/figkit.py`, writes the figure `.astro` files from short Python calls: array with pointers, hash map table, sliding window bracket, stack, linked list, binary tree, graph, grid, DP table, intervals on a timeline, code window (from a marked region of the solution file, with syntax colours), and complexity bars. The output obeys the Astro rules: no braces, escaped `<` and `&`, one class attribute, no ids. Builders still hand-draw the figures that need a special picture, such as the covers.

---

## 4. Correctness and sources

**Tested solutions.** Each problem gets one file, `leetcode/<slug>.py`, at the top level of the repo. It is not served by the site.
- Every rung is its own function: `brute`, `better`, `best`.
- Tests run with pytest: our own examples, the edge cases from the "What matters" card, and a **random differential test**. Every rung is compared with the brute force on at least 500 random small inputs. The brute force is the oracle.
- One timing check runs the best rung at the largest input size the problem allows. It is a sanity check, not a proof.
- Region markers (`# fig: best-code`) select the lines the code cards show.

**Facts.**
- The problem statement and constraints come from the LeetCode problem page, or from neetcode.io for LeetCode premium problems.
- A named algorithm (Kadane, Floyd's cycle detection, Dijkstra, union-find, topological sort) cites a reference such as cp-algorithms.com or Wikipedia.
- The correctness of our code comes from the tests, not from a citation.

**Sources on every short:** the LeetCode problem page, the neetcode.io problem page, any algorithm reference used, and optionally the full tested solution file if the repo is public.

**Originality.** Problem statements are paraphrased, and no LeetCode text is copied. Examples use our own numbers. NeetCode's code, drawings and explanations are not reused. NeetCode is credited as the source of the problem list on the hub and playlist pages.

**Premium problems.** Some problems are LeetCode premium. The likely ones are Encode and Decode Strings, Meeting Rooms, Meeting Rooms II, Alien Dictionary, Graph Valid Tree, Number of Connected Components, and Walls and Gates; each will be checked. For these, the short links neetcode.io's free version.

---

## 5. Site structure

- **Playlists:** `patterns` (19 parts, built first), then one problem playlist per pattern (18). The schema allows one playlist per short, so Blind 75 cannot be a second playlist. It becomes the tag `blind-75`. Every short is also tagged `algorithms` and `leetcode`.
- **Part numbers are fixed now** in full NeetCode order (table in section 8). Wave 1 leaves gaps, and wave 2 fills them, so nothing is renumbered and no share image is made twice. The pilot checks that playlist pages and the "next" navigation handle gaps.
- **Slugs:** `lc-<leetcode-slug>` for problems and `pattern-<id>` for the primers. Figures go in `figures/lc-<slug>/`.
- **Hub (decision 3).** If approved: a `/shorts/leetcode/` page with the 19 playlists in roadmap order and an "All / Blind 75" switch, and a filter that keeps `leetcode` shorts out of the main feed. Built in Phase 0.
- **Music:** consecutive tracks in date order, as the blueprint says.

---

## 6. Coding Patterns playlist (built first)

19 shorts: big O notation, then the 18 patterns in roadmap order. Each primer teaches one technique on a made-up example: the slow way it replaces, the idea, a trace, a tested Python template, its cost, and how to spot it. The full card plan, dates, music and sources are in `docs/leetcode-patterns-plan.md`.

---

## 7. Phases

| Phase | What | Shorts | How |
|---|---|---|---|
| 1. Patterns | The Coding Patterns playlist. Pilot: big O and arrays and hashing, reviewed by the owner, then 4 batches. | 19 | `docs/leetcode-patterns-plan.md` |
| 2. Tooling | Figure kit, solution and test layout, code-to-figure generator, and the hub if decision 3 is yes. Parts of the kit are started during phase 1. | 0 | Lead |
| 3. Problem pilot | **Two Sum** (array and hash, 3 rungs), **Linked List Cycle** (pointer figures, a space-saving rung), **Coin Change** (DP, a greedy counterexample, then 4 rungs), **LRU Cache** (design arc, long code split across cards). **The owner reviews them before scaling.** | 4 | Lead, one at a time |
| 4. Wave 1 | The Blind 75 problems | 75 | 6 batches, at most 5 builders at once |
| 5. Wave 2 | The other 75 NeetCode 150 problems, filling the part-number gaps | 75 | 5 batches |
| 6. Optional | MP4 export for YouTube Shorts | | Decided later |

Each short goes through blueprint Steps 1 and 3 to 7: research, write, draw, verify at 360×640, narrate, and make the share image. Before any figure is drawn, its solution file must pass its tests.

**Wave 1 batches** (Blind 75 problems, grouped by pattern):

| Batch | Patterns | Shorts |
|---|---|---|
| W1-1 | Arrays & Hashing (8), Two Pointers (3), Sliding Window (4) | 15 |
| W1-2 | Stack (1), Binary Search (2), Linked List (6), Tries (3), Heap (1) | 13 |
| W1-3 | Trees (11) | 11 |
| W1-4 | Backtracking (2), Graphs (6), Advanced Graphs (1) | 9 |
| W1-5 | 1-D DP (10), 2-D DP (2) | 12 |
| W1-6 | Greedy (2), Intervals (5), Math & Geometry (3), Bit Manipulation (5) | 15 |

The batches total 75.

---

## 8. All 150 problems, by playlist and part

Order and groups follow the neetcode.io roadmap. The pattern primers are in their own playlist (`docs/leetcode-patterns-plan.md`), so every problem playlist starts at Part 1. "Blind 75: yes" marks wave 1.

### 1. Arrays & Hashing (playlist `arrays-hashing`: 9 problems, 8 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 217 | Contains Duplicate | Easy | yes | `lc-contains-duplicate` |
| 2 | 242 | Valid Anagram | Easy | yes | `lc-valid-anagram` |
| 3 | 1 | Two Sum | Easy | yes | `lc-two-sum` |
| 4 | 49 | Group Anagrams | Medium | yes | `lc-group-anagrams` |
| 5 | 347 | Top K Frequent Elements | Medium | yes | `lc-top-k-frequent-elements` |
| 6 | 238 | Product of Array Except Self | Medium | yes | `lc-product-of-array-except-self` |
| 7 | 36 | Valid Sudoku | Medium |  | `lc-valid-sudoku` |
| 8 | 271 | Encode and Decode Strings | Medium | yes | `lc-encode-and-decode-strings` |
| 9 | 128 | Longest Consecutive Sequence | Medium | yes | `lc-longest-consecutive-sequence` |

### 2. Two Pointers (playlist `two-pointers`: 5 problems, 3 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 125 | Valid Palindrome | Easy | yes | `lc-valid-palindrome` |
| 2 | 167 | Two Sum II Input Array Is Sorted | Medium |  | `lc-two-sum-ii-input-array-is-sorted` |
| 3 | 15 | 3Sum | Medium | yes | `lc-3sum` |
| 4 | 11 | Container With Most Water | Medium | yes | `lc-container-with-most-water` |
| 5 | 42 | Trapping Rain Water | Hard |  | `lc-trapping-rain-water` |

### 3. Sliding Window (playlist `sliding-window`: 6 problems, 4 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 121 | Best Time to Buy and Sell Stock | Easy | yes | `lc-best-time-to-buy-and-sell-stock` |
| 2 | 3 | Longest Substring Without Repeating Characters | Medium | yes | `lc-longest-substring-without-repeating-characters` |
| 3 | 424 | Longest Repeating Character Replacement | Medium | yes | `lc-longest-repeating-character-replacement` |
| 4 | 567 | Permutation in String | Medium |  | `lc-permutation-in-string` |
| 5 | 76 | Minimum Window Substring | Hard | yes | `lc-minimum-window-substring` |
| 6 | 239 | Sliding Window Maximum | Hard |  | `lc-sliding-window-maximum` |

### 4. Stack (playlist `stack`: 7 problems, 1 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 20 | Valid Parentheses | Easy | yes | `lc-valid-parentheses` |
| 2 | 155 | Min Stack | Medium |  | `lc-min-stack` |
| 3 | 150 | Evaluate Reverse Polish Notation | Medium |  | `lc-evaluate-reverse-polish-notation` |
| 4 | 22 | Generate Parentheses | Medium |  | `lc-generate-parentheses` |
| 5 | 739 | Daily Temperatures | Medium |  | `lc-daily-temperatures` |
| 6 | 853 | Car Fleet | Medium |  | `lc-car-fleet` |
| 7 | 84 | Largest Rectangle in Histogram | Hard |  | `lc-largest-rectangle-in-histogram` |

### 5. Binary Search (playlist `binary-search`: 7 problems, 2 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 704 | Binary Search | Easy |  | `lc-binary-search` |
| 2 | 74 | Search a 2D Matrix | Medium |  | `lc-search-a-2d-matrix` |
| 3 | 875 | Koko Eating Bananas | Medium |  | `lc-koko-eating-bananas` |
| 4 | 153 | Find Minimum in Rotated Sorted Array | Medium | yes | `lc-find-minimum-in-rotated-sorted-array` |
| 5 | 33 | Search in Rotated Sorted Array | Medium | yes | `lc-search-in-rotated-sorted-array` |
| 6 | 981 | Time Based Key Value Store | Medium |  | `lc-time-based-key-value-store` |
| 7 | 4 | Median of Two Sorted Arrays | Hard |  | `lc-median-of-two-sorted-arrays` |

### 6. Linked List (playlist `linked-list`: 11 problems, 6 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 206 | Reverse Linked List | Easy | yes | `lc-reverse-linked-list` |
| 2 | 21 | Merge Two Sorted Lists | Easy | yes | `lc-merge-two-sorted-lists` |
| 3 | 143 | Reorder List | Medium | yes | `lc-reorder-list` |
| 4 | 19 | Remove Nth Node From End of List | Medium | yes | `lc-remove-nth-node-from-end-of-list` |
| 5 | 138 | Copy List With Random Pointer | Medium |  | `lc-copy-list-with-random-pointer` |
| 6 | 2 | Add Two Numbers | Medium |  | `lc-add-two-numbers` |
| 7 | 141 | Linked List Cycle | Easy | yes | `lc-linked-list-cycle` |
| 8 | 287 | Find the Duplicate Number | Medium |  | `lc-find-the-duplicate-number` |
| 9 | 146 | LRU Cache | Medium |  | `lc-lru-cache` |
| 10 | 23 | Merge K Sorted Lists | Hard | yes | `lc-merge-k-sorted-lists` |
| 11 | 25 | Reverse Nodes in K Group | Hard |  | `lc-reverse-nodes-in-k-group` |

### 7. Trees (playlist `trees`: 15 problems, 11 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 226 | Invert Binary Tree | Easy | yes | `lc-invert-binary-tree` |
| 2 | 104 | Maximum Depth of Binary Tree | Easy | yes | `lc-maximum-depth-of-binary-tree` |
| 3 | 543 | Diameter of Binary Tree | Easy |  | `lc-diameter-of-binary-tree` |
| 4 | 110 | Balanced Binary Tree | Easy |  | `lc-balanced-binary-tree` |
| 5 | 100 | Same Tree | Easy | yes | `lc-same-tree` |
| 6 | 572 | Subtree of Another Tree | Easy | yes | `lc-subtree-of-another-tree` |
| 7 | 235 | Lowest Common Ancestor of a Binary Search Tree | Medium | yes | `lc-lowest-common-ancestor-of-a-binary-search-tree` |
| 8 | 102 | Binary Tree Level Order Traversal | Medium | yes | `lc-binary-tree-level-order-traversal` |
| 9 | 199 | Binary Tree Right Side View | Medium |  | `lc-binary-tree-right-side-view` |
| 10 | 1448 | Count Good Nodes in Binary Tree | Medium |  | `lc-count-good-nodes-in-binary-tree` |
| 11 | 98 | Validate Binary Search Tree | Medium | yes | `lc-validate-binary-search-tree` |
| 12 | 230 | Kth Smallest Element in a BST | Medium | yes | `lc-kth-smallest-element-in-a-bst` |
| 13 | 105 | Construct Binary Tree from Preorder and Inorder Traversal | Medium | yes | `lc-construct-binary-tree-from-preorder-and-inorder-traversal` |
| 14 | 124 | Binary Tree Maximum Path Sum | Hard | yes | `lc-binary-tree-maximum-path-sum` |
| 15 | 297 | Serialize and Deserialize Binary Tree | Hard | yes | `lc-serialize-and-deserialize-binary-tree` |

### 8. Tries (playlist `tries`: 3 problems, 3 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 208 | Implement Trie Prefix Tree | Medium | yes | `lc-implement-trie-prefix-tree` |
| 2 | 211 | Design Add and Search Words Data Structure | Medium | yes | `lc-design-add-and-search-words-data-structure` |
| 3 | 212 | Word Search II | Hard | yes | `lc-word-search-ii` |

### 9. Heap / Priority Queue (playlist `heap`: 7 problems, 1 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 703 | Kth Largest Element in a Stream | Easy |  | `lc-kth-largest-element-in-a-stream` |
| 2 | 1046 | Last Stone Weight | Easy |  | `lc-last-stone-weight` |
| 3 | 973 | K Closest Points to Origin | Medium |  | `lc-k-closest-points-to-origin` |
| 4 | 215 | Kth Largest Element in an Array | Medium |  | `lc-kth-largest-element-in-an-array` |
| 5 | 621 | Task Scheduler | Medium |  | `lc-task-scheduler` |
| 6 | 355 | Design Twitter | Medium |  | `lc-design-twitter` |
| 7 | 295 | Find Median From Data Stream | Hard | yes | `lc-find-median-from-data-stream` |

### 10. Backtracking (playlist `backtracking`: 9 problems, 2 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 78 | Subsets | Medium |  | `lc-subsets` |
| 2 | 39 | Combination Sum | Medium | yes | `lc-combination-sum` |
| 3 | 46 | Permutations | Medium |  | `lc-permutations` |
| 4 | 90 | Subsets II | Medium |  | `lc-subsets-ii` |
| 5 | 40 | Combination Sum II | Medium |  | `lc-combination-sum-ii` |
| 6 | 79 | Word Search | Medium | yes | `lc-word-search` |
| 7 | 131 | Palindrome Partitioning | Medium |  | `lc-palindrome-partitioning` |
| 8 | 17 | Letter Combinations of a Phone Number | Medium |  | `lc-letter-combinations-of-a-phone-number` |
| 9 | 51 | N Queens | Hard |  | `lc-n-queens` |

### 11. Graphs (playlist `graphs`: 13 problems, 6 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 200 | Number of Islands | Medium | yes | `lc-number-of-islands` |
| 2 | 133 | Clone Graph | Medium | yes | `lc-clone-graph` |
| 3 | 695 | Max Area of Island | Medium |  | `lc-max-area-of-island` |
| 4 | 417 | Pacific Atlantic Water Flow | Medium | yes | `lc-pacific-atlantic-water-flow` |
| 5 | 130 | Surrounded Regions | Medium |  | `lc-surrounded-regions` |
| 6 | 994 | Rotting Oranges | Medium |  | `lc-rotting-oranges` |
| 7 | 286 | Walls and Gates | Medium |  | `lc-walls-and-gates` |
| 8 | 207 | Course Schedule | Medium | yes | `lc-course-schedule` |
| 9 | 210 | Course Schedule II | Medium |  | `lc-course-schedule-ii` |
| 10 | 684 | Redundant Connection | Medium |  | `lc-redundant-connection` |
| 11 | 323 | Number of Connected Components in an Undirected Graph | Medium | yes | `lc-number-of-connected-components-in-an-undirected-graph` |
| 12 | 261 | Graph Valid Tree | Medium | yes | `lc-graph-valid-tree` |
| 13 | 127 | Word Ladder | Hard |  | `lc-word-ladder` |

### 12. Advanced Graphs (playlist `advanced-graphs`: 6 problems, 1 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 332 | Reconstruct Itinerary | Hard |  | `lc-reconstruct-itinerary` |
| 2 | 1584 | Min Cost to Connect All Points | Medium |  | `lc-min-cost-to-connect-all-points` |
| 3 | 743 | Network Delay Time | Medium |  | `lc-network-delay-time` |
| 4 | 778 | Swim in Rising Water | Hard |  | `lc-swim-in-rising-water` |
| 5 | 269 | Alien Dictionary | Hard | yes | `lc-alien-dictionary` |
| 6 | 787 | Cheapest Flights Within K Stops | Medium |  | `lc-cheapest-flights-within-k-stops` |

### 13. 1-D Dynamic Programming (playlist `dp-1d`: 12 problems, 10 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 70 | Climbing Stairs | Easy | yes | `lc-climbing-stairs` |
| 2 | 746 | Min Cost Climbing Stairs | Easy |  | `lc-min-cost-climbing-stairs` |
| 3 | 198 | House Robber | Medium | yes | `lc-house-robber` |
| 4 | 213 | House Robber II | Medium | yes | `lc-house-robber-ii` |
| 5 | 5 | Longest Palindromic Substring | Medium | yes | `lc-longest-palindromic-substring` |
| 6 | 647 | Palindromic Substrings | Medium | yes | `lc-palindromic-substrings` |
| 7 | 91 | Decode Ways | Medium | yes | `lc-decode-ways` |
| 8 | 322 | Coin Change | Medium | yes | `lc-coin-change` |
| 9 | 152 | Maximum Product Subarray | Medium | yes | `lc-maximum-product-subarray` |
| 10 | 139 | Word Break | Medium | yes | `lc-word-break` |
| 11 | 300 | Longest Increasing Subsequence | Medium | yes | `lc-longest-increasing-subsequence` |
| 12 | 416 | Partition Equal Subset Sum | Medium |  | `lc-partition-equal-subset-sum` |

### 14. 2-D Dynamic Programming (playlist `dp-2d`: 11 problems, 2 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 62 | Unique Paths | Medium | yes | `lc-unique-paths` |
| 2 | 1143 | Longest Common Subsequence | Medium | yes | `lc-longest-common-subsequence` |
| 3 | 309 | Best Time to Buy and Sell Stock with Cooldown | Medium |  | `lc-best-time-to-buy-and-sell-stock-with-cooldown` |
| 4 | 518 | Coin Change II | Medium |  | `lc-coin-change-ii` |
| 5 | 494 | Target Sum | Medium |  | `lc-target-sum` |
| 6 | 97 | Interleaving String | Medium |  | `lc-interleaving-string` |
| 7 | 329 | Longest Increasing Path in a Matrix | Hard |  | `lc-longest-increasing-path-in-a-matrix` |
| 8 | 115 | Distinct Subsequences | Hard |  | `lc-distinct-subsequences` |
| 9 | 72 | Edit Distance | Medium |  | `lc-edit-distance` |
| 10 | 312 | Burst Balloons | Hard |  | `lc-burst-balloons` |
| 11 | 10 | Regular Expression Matching | Hard |  | `lc-regular-expression-matching` |

### 15. Greedy (playlist `greedy`: 8 problems, 2 in Blind 75)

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

### 16. Intervals (playlist `intervals`: 6 problems, 5 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 57 | Insert Interval | Medium | yes | `lc-insert-interval` |
| 2 | 56 | Merge Intervals | Medium | yes | `lc-merge-intervals` |
| 3 | 435 | Non Overlapping Intervals | Medium | yes | `lc-non-overlapping-intervals` |
| 4 | 252 | Meeting Rooms | Easy | yes | `lc-meeting-rooms` |
| 5 | 253 | Meeting Rooms II | Medium | yes | `lc-meeting-rooms-ii` |
| 6 | 1851 | Minimum Interval to Include Each Query | Hard |  | `lc-minimum-interval-to-include-each-query` |

### 17. Math & Geometry (playlist `math-geometry`: 8 problems, 3 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 48 | Rotate Image | Medium | yes | `lc-rotate-image` |
| 2 | 54 | Spiral Matrix | Medium | yes | `lc-spiral-matrix` |
| 3 | 73 | Set Matrix Zeroes | Medium | yes | `lc-set-matrix-zeroes` |
| 4 | 202 | Happy Number | Easy |  | `lc-happy-number` |
| 5 | 66 | Plus One | Easy |  | `lc-plus-one` |
| 6 | 50 | Pow(x, n) | Medium |  | `lc-powx-n` |
| 7 | 43 | Multiply Strings | Medium |  | `lc-multiply-strings` |
| 8 | 2013 | Detect Squares | Medium |  | `lc-detect-squares` |

### 18. Bit Manipulation (playlist `bit-manipulation`: 7 problems, 5 in Blind 75)

| Part | # | Problem | Level | Blind 75 | Short slug |
|---|---|---|---|---|---|
| 1 | 136 | Single Number | Easy |  | `lc-single-number` |
| 2 | 191 | Number of 1 Bits | Easy | yes | `lc-number-of-1-bits` |
| 3 | 338 | Counting Bits | Easy | yes | `lc-counting-bits` |
| 4 | 190 | Reverse Bits | Easy | yes | `lc-reverse-bits` |
| 5 | 268 | Missing Number | Easy | yes | `lc-missing-number` |
| 6 | 371 | Sum of Two Integers | Medium | yes | `lc-sum-of-two-integers` |
| 7 | 7 | Reverse Integer | Medium |  | `lc-reverse-integer` |

