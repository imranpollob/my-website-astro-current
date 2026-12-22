# Builder brief: one new Go or Rust short

You are building **one** short for the Go or Rust playlist on imranpollob.com. It fills a gap in a course that already exists. Other builders work in parallel on other parts. The lead (the agent that started you) reviews your work, does the final build, and commits. **Read this whole brief before you start.**

## What the owner wants

- **Animation is the main thing.** The figures must *show* the idea: values in boxes, memory, pointers or borrows as arrows, a program stepping line by line, output appearing. A learner should understand by watching. A static code box where a walk-through is possible is a miss.
- **Appropriate for learning.** Start from what the learner already knows from earlier parts. Build the idea step by step. Show the trap after the rule, with the real error or wrong output.
- **Quality and understanding over card count.** About 12 to 18 cards.
- **Every fact is true for today's toolchain**: Go 1.27.5, Rust 1.99 (edition 2024). Run it; never recall it.

## Read first

1. `docs/lang-shorts-plan.md`: your part's entry (what to teach, neighbours, what is already covered, sources).
2. Section 1 of `docs/go-shorts-plan.md` or `docs/rust-shorts-plan.md`: the series rules (text and code, code in figures, colours, the analogy habit). They all apply.
3. **The neighbouring shorts** named in your entry: their YAML in `src/content/shorts/` and their figures. Match their voice. Do not reteach what they cover; point to them in one sentence ("Part 4 showed that slices share their lockers").
4. `docs/shorts-blueprint.md`: YAML schema, writing style, figures, colours, animation classes (`move`, `out`, `fade`, `pop`, `up`, ...), Astro gotchas, code in figures. All of it applies.
5. For animation and timing, study a recent animated short: `src/content/shorts/lc-two-sum-ii-input-array-is-sorted.yaml` with `scripts/problems/lc-two-sum-ii-input-array-is-sorted/figures.py` (code card with highlights synced to the narration, step walks), and `scripts/patterns/two-pointers/figures.py` (helpers: `cell`, `row`, `ptr`, `walk`, `swap_text`, `code_window`, `caption`, `txt`).
6. `docs/patterns-builder-brief.md`, section "Lessons from earlier batches", and the "Special cases" in `docs/problems-builder-brief.md` (keyword colour, `rm` with literal paths, late-appearing animations, figure names). They apply.

## The card shape

1. **Cover.** The title is a question (like the neighbours: "Why do Go slices surprise people?"). The figure hints at the idea.
2. **The hook** (1 to 2 cards). A short snippet and a puzzle: what does it print, or why does it not compile? Then a mid-deck quiz with the prompt "Think before you tap."
3. **The ideas** (most of the deck). One idea per card, each with an analogy where it helps, a small snippet in a code window, and an animation that shows what happens: memory, values, arrows, the output appearing. Sync every animation to the words of the narration.
4. **A walk** (1 to 2 cards): one program stepped line by line, the highlighted line moving with the narration, the state changing beside it.
5. **Watch out** (1 to 3 cards): the common mistakes, with the **real** compiler error or the real wrong output from your run.
6. **Quiz** (3 questions) and **recap** (3 points and a tagline), like the neighbours.

The narration must make sense without the code (the series rule: body text has no symbols; name code in words).

## Code: every snippet is compiled and run

Snippets live in `scripts/lang/<slug>/` and are checked by `python3 scripts/lang/check.py <slug>`, which must print "all ok". Its docstring gives the layout:

- **Go:** `go.mod` (`module example.com/<slug>`, `go 1.27`); each program in `run/<name>/main.go` with its exact output in `run/<name>/out.txt`; a program that must panic has `run/<name>/stderr.txt` with text the panic contains; code that must not build goes in `fail/<name>/main.go` with `fail/<name>/err.txt`. `go vet` must pass on every `run` program.
- **Rust:** `Cargo.toml` (edition 2024, no dependencies) with a `src/main.rs` that does nothing; each program in `examples/<name>.rs` with its exact output in `examples/<name>.out` (or `.stderr` for a panic); code that must not compile in `fail/<name>.rs` with `fail/<name>.err` (for example `error[E0382]`). `cargo clippy -- -D warnings` must pass on every example. The checker builds into `/tmp/claude-1000/lang-target/<slug>`, never inside the repo.
- A snippet shown on a card is a **slice of a checked file**. Your `figures.py` reads the lines from the file (mark the shown lines with comments, or by line range), so the card and the checked code cannot drift. Compile errors and outputs shown on cards come from the checker's real run.
- A card about a crate the playlist uses later (serde, tokio, alloy) may show its code only if you also check it; otherwise describe it in words. The default is std only.

## Your files (touch nothing else)

- `src/content/shorts/<slug>.yaml`
- `src/components/shorts/figures/<slug>/`: generated by your `figures.py`
- `scripts/lang/<slug>/`: the snippets and `figures.py`
- `public/shorts/<slug>/audio/`: made by the narrate command

**Do not edit** shared files: `player.css`, `playlists.ts`, `pronunciations.json`, `scripts/lang/check.py`, the blueprint, the plans, or other shorts. If you need a pronunciation rule or a player change, put it in your report.

## Steps

1. **Sources.** Read every source named in your plan entry (and any you add): check each URL returns HTTP 200 and says what your card claims. Drop a claim you cannot support. Official docs first (go.dev, pkg.go.dev, doc.rust-lang.org).
2. **Snippets.** Write them, run the checker, make them pass. Keep each shown snippet within about 40 characters per line and 9 lines (13 px minimum); longer code becomes a diagram or an overview.
3. **YAML.** Use the slug, part, date and music from your assignment. `tags: [go]` or `[rust]`, plus `concurrency` or `blockchain` if your topic is one (go-performance: `[go]`; rust-threads: `[rust, concurrency]`). `playlist: { id: go|rust, part: <part> }`. Sources: the ones you used, official first.
4. **Draw.** `python3 -I scripts/lang/<slug>/figures.py src/components/shorts/figures/<slug>`. Generate the figures **before** the YAML names them.
5. **Narrate.** `npm run narrate -- <slug>`. The GPU is shared: on a CUDA memory error wait a minute and retry. Read the word timings in `public/shorts/<slug>/audio/manifest.json`, **sync every animation to the words**, and regenerate the figures. If you change card text afterwards, narrate again.
6. **Verify.** One shared dev server runs at **http://localhost:4330**. Do not start your own. Do not run `astro build`, `astro check`, `astro preview` or `npm run og:shorts` (the lead does these).
   - `node scripts/patterns/frames.mjs <your CDP port> http://localhost:4330/shorts/<slug>/ <your scratch dir> 2:15 3:15 ...`: every card must say ok.
   - Timed frames of every animated card, joined with `node scripts/patterns/strip.mjs`, and **look at them**: order of events, nothing clipped or overlapping, old values gone before new ones show, the animation matching the narration.
   - Look at every card.
7. **Report** to the lead with `hc send <lead address> "<report>"`: the URL, the card count, what each animation shows, the checker result, sources, anything unverified, and any pronunciation needs (for example rune, iota, pprof, usize, FnMut). Keep it short; put detail in `report.md` in your scratch dir and send its path. Then stop. Do not commit or push.

## Rules

- No subagents. Do not start any other agents or servers. Do not kill processes you did not start.
- Use your own scratch directory: `/tmp/claude-1000/lang-<slug>/`.
- No em dashes in the text. Spoken text has no symbols. Write numbers and operators in words in the narration; figures can show symbols.
- **Close your headless Chrome before you report** (kill the Chrome you started on your CDP port, by its process id).
- **Do not break the shared dev server.** A YAML file with a bad indent, or a figure it names that does not exist yet, breaks every short page for every builder. Keep the YAML valid whenever you save it.
- Never `rm` with a variable in the path; write literal paths.
