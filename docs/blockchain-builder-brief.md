# Builder brief: one Blockchain short

You are building **one** short for the new Blockchain playlist on imranpollob.com. The playlist teaches how blockchains work, from hashes to rollups, for engineers preparing for blockchain interviews. The shorts are **conceptual explainers**: teach the idea, why it matters and the classic trap. They are not a course in any tool. Four other builders work in parallel on other parts. The lead (the agent that started you) reviews your work, does the final build, and commits. **Read this whole brief before you start.**

## What the owner wants

- **Animation is the main thing.** The figures must *show* the idea: hashes changing, blocks linking and breaking, messages flying between nodes, votes adding up to a quorum, coins moving, a chain splitting and healing. A learner should understand by watching. A static diagram where a moving one is possible is a miss.
- **Appropriate for learning.** Start from what the learner knows from earlier parts. Build the idea step by step, with an everyday analogy where it helps. Show the trap or the attack after the rule.
- **Interview ready.** The quiz asks what an interviewer would ask. No "in an interview, say" line anywhere.
- **Quality and understanding over card count.** About 12 to 18 cards.
- **Every fact is true and sourced.** Numbers come from your checked simulations or a fetched primary source, never from memory or from the plan.

## Read first

1. `docs/blockchain-shorts-plan.md`: the series rules, the final order, and your part's entry (what to teach, what to animate, what to simulate, links, sources). The series rules are binding, especially the rule on facts that change with upgrades.
2. `docs/shorts-blueprint.md`: YAML schema, writing style, figures, colours, animation classes (`move`, `out`, `fade`, `pop`, `up`, ...), Astro gotchas. All of it applies.
3. Two finished shorts with rich animation, for voice and technique: `src/content/shorts/solidity-mev.yaml` with `scripts/lang/solidity-mev/figures.py`, and `src/content/shorts/lc-two-sum-ii-input-array-is-sorted.yaml` with `scripts/problems/lc-two-sum-ii-input-array-is-sorted/figures.py`. Helpers worth copying: `scripts/patterns/two-pointers/figures.py` (`cell`, `row`, `ptr`, `walk`, `swap_text`, `code_window`, `caption`, `txt`).
4. The shorts your entry links to in other playlists (their YAML in `src/content/shorts/`), so you point to them correctly and do not reteach them.
5. `docs/patterns-builder-brief.md`, section "Lessons from earlier batches", and "Special cases" in `docs/problems-builder-brief.md` (`rm` with literal paths, late-appearing animations, figure names). They apply. Never use a one-letter word in a figure name (for example `not-a-law`): it silently cuts the short off at that card. Use `not-law` or `no-law` instead.
6. Optional map: `~/Coding/blockchain-ecosystem/learning/` (modules m1 to m9). It is an outline with good source lists; verify anything you take from it.

The earlier Blockchain parts are being built at the same time as yours and may not exist yet. Point to them by number and idea as the plan says ("Part three showed how a Merkle root commits to a list"), and use the plan's shared vocabulary and cast (Alice, Bob, Carol, Mallory; V1, V2 for validators), so the series reads as one.

## The card shape

1. **Cover.** The title is the question in your plan entry. The figure hints at the idea.
2. **The hook** (1 to 2 cards). A scene and a puzzle: who gets the coin, which chain wins, can Mallory rewrite it? Then a mid-deck quiz with the prompt "Think before you tap."
3. **The ideas** (most of the deck). One idea per card, an analogy where it helps, and an animation that shows it happening. Most cards are diagrams, not code. Sync every animation to the words of the narration.
4. **A walk** (1 to 2 cards): one process stepped through (a proof checked hash by hash, a voting round message by message, a transaction stage by stage), the state changing as the narration moves.
5. **Watch out** (1 to 3 cards): the common misconception or the real attack, with its source.
6. **Quiz** (3 questions, interview style) and **recap** (3 points and a tagline).

The narration must make sense without the figures. Body text has no symbols: write numbers and operators in words ("two f plus one"). Figures can show symbols and hex.

## Numbers: every one comes from a checked simulation

Your simulations live in `scripts/lang/<slug>/sims/` and are checked by `python3 scripts/lang/check.py <slug>`, which must print "all ok". Its docstring gives the layout:

- `sims/<name>.py` runs with the shared Python env `~/.cache/bc-venv` (Python 3.12 standard library, plus **py_ecc 8.0.0** for BLS12-381 and **pycryptodome 4.8.0** for Keccak-256 and RIPEMD-160), from inside `sims/`, with a fixed hash seed. It must exit 0. **Assert every fact a card states** inside it: the proof length, the overlap of two quorums, the reorg that reverses a credit.
- `sims/<name>.out` (optional) holds its exact output; with it, the checker compares.
- A helper module shared by your sims goes in `sims/_<name>.py` (a leading underscore means the checker does not run it as a sim).
- `cmd/<name>.sh` with `cmd/<name>.out` for a command whose output a card shows (for example `cast keccak`), as in the Solidity shorts.
- Seed every random generator (`random.Random(7)`), and sort anything you print from a set or dict.
- **Do not install packages**, and do not use the network inside a sim. If you need a data file (the BIP-39 wordlist), download it once into `sims/`, and give its URL and SHA-256 in your report.
- **Crypto must match published test vectors.** Hashes, keys, addresses, BIP-32 and BIP-39 derivations, signatures: assert at least one official known-answer vector (from the FIPS, BIP, EIP or RFC document, or a `cast` cross-check). A toy (a small curve, a small group) is fine for a picture, but label it "toy" on the card.
- **`figures.py` reads its numbers from your sims** (import the sim's functions, or parse its `.out`). Never retype a number into a figure.
- Protocol constants (slots per epoch, blob retention, max effective balance, challenge windows) come from a fetched primary source. Name it in your report. If a constant changed in a recent upgrade, use the current value and say so.

## Your files (touch nothing else)

- `src/content/shorts/<slug>.yaml`
- `src/components/shorts/figures/<slug>/`: generated by your `figures.py`
- `scripts/lang/<slug>/`: `sims/`, optional `cmd/`, and `figures.py`
- `public/shorts/<slug>/audio/`: made by the narrate command

**Do not edit** shared files: `player.css`, `playlists.ts`, `pronunciations.json`, `scripts/lang/check.py`, the blueprint, the plans, or other shorts. If you need a pronunciation rule or a player change, put it in your report. Rules already exist for UTXO, BFT, PBFT, BLS, MPC, HSM, PBS, ZK, secp256k1, BIP-32/39/44, LMD, FFG, SNARK and STARK; check `src/components/shorts/pronunciations.json` before asking.

## Steps

1. **Sources.** Read every source in your plan entry (and any you add): check each URL returns HTTP 200 and says what your card claims. Drop a claim you cannot support. Prefer primary sources: the Bitcoin whitepaper and developer docs, ethereum.org, EIPs and BIPs, the Ethereum consensus specs, the original papers, a project's own docs or post-mortem.
2. **Sims.** Write them, run the checker, make them pass.
3. **YAML.** The slug, part, date and music from your assignment. `tags` as the plan says. `playlist: { id: blockchain, part: <part> }`. `draft: false`. Sources: the ones you used, primary first.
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
- No price talk, no investment advice, no token promotion. Hacks and incidents are stated only as their sources state them.
- **Close your headless Chrome before you report** (kill the Chrome you started on your CDP port, by its process id).
- **Do not break the shared dev server.** A YAML file with a bad indent, or a figure it names that does not exist yet, breaks every short page for every builder. Keep the YAML valid whenever you save it.
- Never `rm` with a variable in the path; write literal paths.
- The machine has 15 GB of RAM shared by five builders: keep only one headless Chrome and one heavy command running at a time.
