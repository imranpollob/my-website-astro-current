# Builder brief: one NeetCode 150 problem short

You are building **one** short that solves one coding interview problem, for imranpollob.com. Other builders work in parallel on other problems. The lead (the agent that started you) reviews your work, does the final build, and commits. **Read this whole brief before you start.**

The owner approved the card shape below on 2026-12-21, from the pilot: `lc-valid-palindrome`, `lc-container-with-most-water` and `lc-coin-change`. Study the one closest to your problem, and follow the shape closely.

## What makes these shorts good (the owner's priorities)

- **Animation is the main thing.** The figures must *show* the problem and the solution step by step, so a learner understands by watching. A static diagram where a walk-through is possible is a miss.
- **Explain the problem first. Build intuition without giving the answer away. Start with the plain solution, then move step by step to the best one.**
- **Quality and understanding over card count.** About 12 to 16 cards for an easy problem, 15 to 22 for a medium one.
- When the code is long, show an **overview** (the key lines, or the steps in words) instead of every line.

## Read first

- `docs/leetcode-shorts-plan.md`, sections 1 and 2: the card shape, the no-spoiler rule, ladder rules, tests and sources.
- **Your pattern short** (given in your assignment): its YAML in `src/content/shorts/` and its `scripts/patterns/<pattern>/`. Your short points back to it on "The key idea" card and must **not** reuse its example numbers or reteach it.
- The approved template for style and animation: `src/content/shorts/two-pointers.yaml` and `scripts/patterns/two-pointers/figures.py`. Copy its helpers (`cell`, `row`, `ptr`, `walk`, `swap_text`, `code_window`, `caption`, `txt`).
- `docs/shorts-blueprint.md`: the house rules for the YAML schema, writing style, figures, colours, animation classes (`move`, `out`, `fade`, ...), Astro gotchas and code in figures. **All of it applies.**
- `docs/patterns-builder-brief.md`, the section "Lessons from earlier batches". All of it applies here too.

## The card shape

Follow this order (details in the plan, section 1):

1. **Cover.** The problem name as the title. The figure shows an example input and its answer. No technique named.
2. **The problem** (1 to 2 cards). The task in your own words, with an animated example.
3. **The rules.** Only the constraints that change the solution, and what they imply.
4. **Think first** (1 to 2 cards, titles are questions), then a mid-deck quiz with the prompt "Think before you tap." that tests the nudge, not the answer.
5. **The obvious way** (2 to 3 cards): animated, then its cost, naming the repeated work.
6. **The key idea.** The first card that names the pattern. Point to the pattern short in the narration, for example "This is the two pointers pattern, part one of Coding Patterns."
7. **Why it works** (when the shortcut's safety is not obvious).
8. **The walk** (1 to 3 cards): the better solution step by step on the example, synced to the narration.
9. **More rungs** if the problem has a real middle step.
10. **The code** or an overview. **The cost**, old against new. **Watch out** (optional). **Quiz** (3 questions) and **recap**.

**No spoilers:** the cover, the intro, the summary and every card before "The key idea" never name the technique or the data structure of the answer.

## Special cases
- **Keyword colour in code figures:** if you copy a `colour_line` helper from another short's figures.py, check that it keeps the keyword colour when it merges a space: `parts[-1] = (parts[-1][0] + tok, parts[-1][1])`. Older copies wrote `col` there, which turned every keyword back to plain text.
- **Deleting files:** write every `rm` with a literal path, like `rm -f /tmp/claude-1000/problems-<slug>/*.png`. An `rm` on a variable path (`$D/*.png`) stops you at a permission prompt that nobody answers.
- **Animations that appear later:** `drop`, `slide` and `shake` move an element but do not hide it before their delay, so it shows from the first frame. If the element should only appear at its cue, wrap it in a `fade` (or `pop`) group with the same delay.
- **Figure names:** never start a figure name with a single letter word (like `a-dot` or `one-at-a-time` inside a word); the figure index turns names into PascalCase and back, which breaks them. Use a longer first word.

- **No pattern short.** Problems in the Hashing, Graphs, Matrix and Math, and Design groups have no pattern short behind them. On "The key idea" card, name the idea in plain words. If a Coding Patterns short is closely related, point to it once (Two Sum points to Two Pointers for the sorted version). For the pattern short source, use the related short if you point to one, or leave it out.
- **Your pattern short may already use your problem.** Several pattern shorts used a classic problem as their example: Island used counting islands, Merge Intervals merged meetings, and Linked List Reversal reversed a list. Read the pattern short first. If it already walked through your problem, do not repeat its walk. Go deeper instead: the edge cases, the ladder from the obvious way, a different example, and the variations. Say once that the pattern short introduced it.
- **Linked lists, trees and graphs.** Draw nodes and arrows, not arrays, and animate the pointer or call stack changes step by step.
- **Design problems** have no brute force. Their ladder is the naive design, the operation that gets slow, then the right structure.

## Your files (touch nothing else)

- `src/content/shorts/<slug>.yaml`
- `src/components/shorts/figures/<slug>/`: generated by your `figures.py`
- `scripts/problems/<slug>/`: `solution.py` (every rung as its own function), `test_solution.py`, `figures.py`
- `public/shorts/<slug>/audio/`: made by the narrate command

**Do not edit** shared files: `player.css`, `playlists.ts`, `pronunciations.json`, the blueprint, the plans, or other shorts. If you need a pronunciation rule or a player change, put it in your report.

## Steps

1. **Read the official problem.** Fetch the statement, constraints and examples from LeetCode's GraphQL endpoint (the problem page itself returns 403 to scripts):

   ```
   curl -s -A 'Mozilla/5.0' -H 'Content-Type: application/json' -H 'Referer: https://leetcode.com/problems/<lc-slug>/' https://leetcode.com/graphql -d '{"query":"query q($s:String!){question(titleSlug:$s){title difficulty content exampleTestcases}}","variables":{"s":"<lc-slug>"}}'
   ```

   Read it carefully: the exact input, output, edge cases and limits. Paraphrase it, never copy it. Find a reference for any named algorithm (cp-algorithms, Wikipedia, USACO Guide) and check each source returns HTTP 200.
2. **Code and tests.** Every rung in `solution.py`, Python 3.12. Tests: the official examples as fixed cases, your own examples, the edge cases, the exact trace each walk shows, and at least 1,000 random cases comparing every rung with the brute force. Run `python3 -m pytest -q -p no:cacheprovider scripts/problems/<slug>`. All must pass before you draw.
3. **Write the YAML.** Use the given slug, part, date and music. Set `tags: [algorithms, interviews, leetcode, blind-75]` for a Blind 75 problem, or `tags: [algorithms, interviews, leetcode]` for any other NeetCode 150 problem, and `playlist: { id: neetcode-150, part: <part> }`, where the part is the problem's number in section 5 of the plan, counted from 1 to 150 across all groups. Sources: the LeetCode problem page (`https://leetcode.com/problems/<lc-slug>/`), the neetcode.io problem page (NeetCode's slug often differs from LeetCode's, for example `is-palindrome`, so look it up in `https://neetcode.io/sitemap.xml` and use the `https://neetcode.io/problems/<neetcode-slug>/question` form; every URL there returns 200, so a status check cannot catch a wrong slug), your pattern short (`https://imranpollob.com/shorts/<pattern-slug>/`), and any algorithm reference.
4. **Draw.** Write `figures.py` and run `python3 -I scripts/problems/<slug>/figures.py src/components/shorts/figures/<slug>`. Code cards must match `solution.py` line for line; check this with a small script.
5. **Narrate.** `npm run narrate -- <slug>`. The GPU is shared, so on a CUDA memory error wait a minute and retry. Then read the word timings in `public/shorts/<slug>/audio/manifest.json`, **sync your walk animations to the words** (as `two-pointers` does), and regenerate the figures. If you change card text afterwards, narrate again.
6. **Verify.** One shared dev server runs at **http://localhost:4330**. Do not start your own, and do not run `astro build`, `astro preview` or `npm run og:shorts`.
   - Do not run `npx astro check`: it takes over 1 GB and several builders running it at once fill the memory. The lead builds your short in a clean copy during review, which catches content errors.
   - `node scripts/patterns/frames.mjs <your CDP port> http://localhost:4330/shorts/<slug>/ <your scratch dir> 2:15 3:15 ...`: every card must say ok.
   - Timed frames of every walk, joined with `node scripts/patterns/strip.mjs`, and **look at them**: order of events, nothing clipped or overlapping, old values gone before new ones show, and the walk matching the narration.
   - Look at every card.
7. **Report** to the lead with `hc send <lead address> "<report>"`: the URL, the card count, the rungs, what each animation shows, sources, test results, anything unverified, and any pronunciation or player needs. Keep it short, put detail in a file and send its path. Then stop. Do not commit or push.

## Rules

- No subagents. Do not start any other agents or servers. Do not kill processes you did not start.
- Use your own scratch directory, for example `/tmp/claude-1000/problems-<slug>/`.
- No em dashes in the text. Spoken text has no symbols. Write numbers and operators in words in the narration; figures can show symbols.
- **Close your headless Chrome before you report** (kill the Chrome you started on your CDP port, by its process id). Earlier builders left theirs running and used up the machine's memory.
- **Do not break the shared dev server.** One YAML file with a bad indent, or a figure it names that does not exist yet, breaks every short page for every builder. Generate the figures first, then add the YAML. Keep the YAML valid whenever you save it.
- Never `rm` with a variable in the path.
