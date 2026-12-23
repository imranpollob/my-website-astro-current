# Builder brief: one System Design short

You are building **one** short for the new System Design playlist on imranpollob.com. The playlist teaches how to design real systems, from caches and queues to exchanges, wallets and rollups, for engineers preparing for system design interviews at blockchain and payments companies. The shorts are **conceptual explainers**: teach the idea, why it matters and the classic trap. They are not a course in any tool. Four other builders work in parallel on other parts. The lead (the agent that started you) reviews your work, does the final build, and commits. **Read this whole brief before you start.**

## What the owner wants

- **Animation is the main thing.** The figures must *show* the design: requests flowing through boxes, a queue filling and draining, a cache hit and a miss, a server failing and traffic moving, a bottleneck glowing, money moving between ledger accounts, a reorg undoing a row. A learner should understand by watching. A static diagram where a moving one is possible is a miss.
- **Appropriate for learning.** Start from what the learner knows from earlier parts. Build the idea step by step, with an everyday analogy where it helps. Show the trap or the attack after the rule.
- **Interview ready.** The quiz asks what an interviewer would ask. No "in an interview, say" line anywhere.
- **Quality and understanding over card count.** About 12 to 18 cards.
- **Every fact is true and sourced.** Numbers come from your checked simulations or a fetched primary source, never from memory or from the plan.

## Read first

1. `docs/system-design-shorts-plan.md`: the series rules, the final order, and your part's entry (what to teach, what to animate, what to simulate, links, sources). The series rules are binding, especially: **Distributed Systems shorts do not exist yet** (never link or name one; explain the idea you need in one card instead), designs are reasonable designs and not a company's real architecture, estimates are labelled as estimates, and facts about chains that change with upgrades need a fetched source.
2. `docs/shorts-blueprint.md`: YAML schema, writing style, figures, colours, animation classes (`move`, `out`, `fade`, `pop`, `up`, ...), Astro gotchas. All of it applies.
3. Finished shorts with rich animation, for voice and technique: `src/content/shorts/bc-exchange-deposits.yaml` with `scripts/lang/bc-exchange-deposits/` (the closest model for a design part: a pipeline of stations and what breaks it), `src/content/shorts/bc-transaction-life.yaml`, and `src/content/shorts/solidity-mev.yaml` with `scripts/lang/solidity-mev/figures.py`. Helpers worth copying: `scripts/patterns/two-pointers/figures.py` (`cell`, `row`, `ptr`, `walk`, `swap_text`, `code_window`, `caption`, `txt`).
4. The shorts your entry links to in other playlists (their YAML in `src/content/shorts/`), so you point to them correctly and do not reteach them.
5. `docs/patterns-builder-brief.md`, section "Lessons from earlier batches", and "Special cases" in `docs/problems-builder-brief.md` (`rm` with literal paths, late-appearing animations, figure names). They apply. Never use a one-letter word in a figure name (for example `not-a-law`): it silently cuts the short off at that card. Use `not-law` or `no-law` instead.
6. Optional: `~/Coding/blockchain-ecosystem/prep/` has company briefings with the design questions these companies ask. Read them for what an interviewer would probe; never name a company's process or quote a briefing on a card.

The earlier System Design parts are being built at the same time as yours and may not exist yet. Point to them in the narration by number and idea as the plan says ("Part twelve stored money as entries in a ledger"), but **do not link them** in `sources` or anywhere else: links within this playlist are spoken only. Links to the Blockchain, Solidity, Go, Identity and Web App Security shorts the plan names are fine (`https://imranpollob.com/shorts/<slug>/`). Use the plan's shared vocabulary and cast (Alice, Bob, Mallory; services named for what they do), so the series reads as one.

## The card shape

**Building-block parts (1 to 12):**

1. **Cover.** The title is the question in your plan entry. The figure hints at the idea.
2. **The hook** (1 to 2 cards). A scene and a puzzle: the site falls over at noon, the cache serves a stale price, a retry charges Alice twice. Then a mid-deck quiz with the prompt "Think before you tap."
3. **The ideas** (most of the deck). One idea per card, an analogy where it helps, and an animation that shows it happening. Most cards are diagrams, not code. Sync every animation to the words of the narration.
4. **A walk** (1 to 2 cards): one request or one failure stepped through, the state changing as the narration moves.
5. **Watch out** (1 to 3 cards): the classic trap, with its source.
6. **Quiz** (3 questions, interview style) and **recap** (3 points and a tagline).

**Design-problem parts (13 to 33)** follow the interview frame, one or two cards each:

1. **Cover**, then **the problem** as a scene (Alice taps Withdraw; ten thousand apps want every new block).
2. **Requirements**: what it must do, and how fast or how safe. Say which matter most.
3. **Estimates**: how big, labelled "made-up numbers for the example", computed in your sim.
4. **A first simple design**, drawn as boxes and arrows, and why it is reasonable.
5. **What breaks it**: the bottleneck or the failure, shown happening. Then the mid-deck quiz ("Think before you tap": what breaks first?).
6. **The better design**, one change at a time, each change animated into the diagram.
7. **A walk**: one request or one failure through the final design, step by step.
8. **The trade-off** and **watch out**: what you gave up, and the trap candidates fall into.
9. **Quiz** (3 follow-up questions an interviewer would ask) and **recap**.

The diagram should grow across the deck: reuse the same boxes and positions from card to card so the learner sees one system being built, not a new picture each time.

The narration must make sense without the figures. Body text has no symbols: write numbers and operators in words ("two f plus one"). Figures can show symbols and hex.

## Numbers: every one comes from a checked simulation

In a design short, "numbers" means estimates (requests per second, storage per year), costs and latencies, and what a toy model of the design does (queue length over time, hit rate, how many retries double-pay). Model the design in a small Python sim and assert what the cards say about it.

Your simulations live in `scripts/lang/<slug>/sims/` and are checked by `python3 scripts/lang/check.py <slug>`, which must print "all ok". Its docstring gives the layout:

- `sims/<name>.py` runs with the shared Python env `~/.cache/bc-venv` (Python 3.12 standard library, plus pycryptodome 4.8.0 for Keccak-256 if you need a real hash), from inside `sims/`, with a fixed hash seed. It must exit 0. **Assert every fact a card states** inside it: the proof length, the overlap of two quorums, the reorg that reverses a credit.
- `sims/<name>.out` (optional) holds its exact output; with it, the checker compares.
- A helper module shared by your sims goes in `sims/_<name>.py` (a leading underscore means the checker does not run it as a sim).
- `cmd/<name>.sh` with `cmd/<name>.out` for a command whose output a card shows (for example `cast keccak`), as in the Solidity shorts.
- Seed every random generator (`random.Random(7)`), and sort anything you print from a set or dict.
- **Do not install packages**, and do not use the network inside a sim. If you need a data file (the BIP-39 wordlist), download it once into `sims/`, and give its URL and SHA-256 in your report.
- **Toy models are labelled.** A design sim is a toy: say so on the card where a number comes from it ("in our toy model"). Real-world latency figures (memory versus disk versus a network round trip) and real limits come from a fetched source, never from memory. Any real hash or signature you show must match a published test vector.
- **`figures.py` reads its numbers from your sims** (import the sim's functions, or parse its `.out`). Never retype a number into a figure.
- Protocol and product constants (slot times, challenge windows, a provider's limits, an HTTP status code) come from a fetched primary source. Name it in your report. If a constant changed recently, use the current value and say so.

## Your files (touch nothing else)

- `src/content/shorts/<slug>.yaml`
- `src/components/shorts/figures/<slug>/`: generated by your `figures.py`
- `scripts/lang/<slug>/`: `sims/`, optional `cmd/`, and `figures.py`
- `public/shorts/<slug>/audio/`: made by the narrate command

**Do not edit** shared files: `player.css`, `playlists.ts`, `pronunciations.json`, `scripts/lang/check.py`, the blueprint, the plans, or other shorts. If you need a pronunciation rule or a player change, put it in your report. Rules already exist for SLO, SLI, SRE, p99, p50, TTL, CDN, CEX, MEV, EIP, GPU, HMAC, IP, OFAC, FATF, TRM, USDC, KYC, ACH, HSM, MPC, API, RPC, JSON, HTTP, SQL, PostgreSQL, RocksDB, ZKsync and more; check `src/components/shorts/pronunciations.json` before asking.

## Steps

1. **Sources.** Read every source in your plan entry (and any you add): check each URL returns HTTP 200 and says what your card claims. Drop a claim you cannot support. Prefer primary sources: the Bitcoin whitepaper and developer docs, ethereum.org, EIPs and BIPs, the Ethereum consensus specs, the original papers, a project's own docs or post-mortem.
2. **Sims.** Write them, run the checker, make them pass.
3. **YAML.** The slug, part, date and music from your assignment. `tags` as the plan says. `playlist: { id: system-design, part: <part> }`. `draft: false`. Sources: the ones you used, primary first. No source or link may point to `/shorts/ds-` or another `/shorts/sd-` page.
4. **Draw.** `python3 -I scripts/lang/<slug>/figures.py src/components/shorts/figures/<slug>` (or run it with `~/.cache/bc-venv/bin/python -s` if it imports your sims). Generate the figures **before** the YAML names them.
5. **Narrate.** `npm run narrate -- <slug>`. The GPU is shared: on a CUDA memory error wait a minute and retry. Read the word timings in `public/shorts/<slug>/audio/manifest.json`, **sync every animation to the words**, and regenerate the figures. If you change card text afterwards, narrate again. A cue that matches words in the card title fires early, because the title is read first.
6. **Verify.** One shared dev server runs at **http://localhost:4330**. Do not start your own. Do not run `astro build`, `astro check`, `astro preview` or `npm run og:shorts` (the lead does these).
   - `node scripts/patterns/frames.mjs <your CDP port> http://localhost:4330/shorts/<slug>/ <your scratch dir> 2:15 3:15 ...`: every card must say ok.
   - Timed frames of every animated card, joined with `node scripts/patterns/strip.mjs`, and **look at them**: order of events, nothing clipped or overlapping, old values gone before new ones show, the animation matching the narration.
   - Look at every card.
7. **Report** to the lead with `hc send <lead address> "<report>"`: the URL, the card count, what each animation shows, the checker result, sources, anything unverified, and any pronunciation needs. Keep it short; put detail in `report.md` in your scratch dir and send its path. Then stop. Do not commit or push.

## Rules

- No subagents. Do not start any other agents or servers. Do not kill processes you did not start.
- Use your own scratch directory: `/tmp/claude-1000/lang-<slug>/`.
- A `drop`, `slide` or `shake` group shows its element before its delay. Wrap the content in a `fade` with the same delay.
- No em dashes in the text. Spoken text has no symbols.
- No price talk, no investment advice, no token promotion. Hacks, outages and incidents are stated only as their sources state them. Never say "this is how <company> does it" unless a fetched engineering post from that company says so.
- **Close your headless Chrome before you report** (kill the Chrome you started on your CDP port, by its process id).
- **Do not break the shared dev server.** A YAML file with a bad indent, or a figure it names that does not exist yet, breaks every short page for every builder. Keep the YAML valid whenever you save it.
- Never `rm` with a variable in the path; write literal paths.
- The machine has 15 GB of RAM shared by five builders: keep only one headless Chrome and one heavy command running at a time.
