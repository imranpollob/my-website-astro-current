# Builder brief: one Solana, Wallets and Smart Accounts, or Tokenization at Banks short

You are building **one** short for one of three new playlists on imranpollob.com, for engineers preparing for interviews at blockchain and payments companies:

| Playlist | id | Slug prefix | Plan | Tags | Generic picture for the general idea |
|---|---|---|---|---|---|
| Solana for Backend Engineers | `solana` | `sol-` | `docs/solana-shorts-plan.md` | `[solana, interviews, blockchain]` | The exchange's deposit watcher and withdrawal sender, with Solana accounts as labelled boxes |
| Wallets and Smart Accounts | `smart-accounts` | `aa-` | `docs/smart-accounts-shorts-plan.md` | `[ethereum, wallets, interviews, blockchain]` | Alice's wallet as a vault with a rule panel; keys as small cards; the bundler and EntryPoint as stations |
| Tokenization at Banks | `tokenization` | `tk-` | `docs/tokenization-shorts-plan.md` | `[tokenization, interviews, blockchain]` | Bank A, Bank B and a custodian with their books; tokens as labelled coins and certificates |

Your assignment names your playlist. **Every part teaches its idea through a worked example** from the plan: the exchange's Solana watcher and sender, the wallet app and its backend, or a bank's digital-asset platform. The shorts are **conceptual explainers**: the idea, why it matters and the classic trap. They are not a course in any tool or command. Four other builders work in parallel on other parts. The lead (the agent that started you) reviews your work, does the final build, and commits. **Read this whole brief before you start.**

## What the owner wants

- **Animation is the main thing.** The figures must *show* the idea: a blockhash clock running out under a signed transaction, a token account appearing beside its owner, a slot skipped in the line; a UserOperation passing validate then execute, a paymaster's deposit draining, a session key bouncing off its cap; a transfer stopped at an identity check, two legs of a trade moving together or not at all, each bank seeing only its own part of a trade. A learner should understand by watching. A static diagram where a moving one is possible is a miss.
- **Appropriate for learning.** Start from what the learner knows from earlier parts. Build the idea step by step, with an everyday analogy where it helps. Show the trap after the rule.
- **Interview ready.** The quiz asks what an interviewer would ask. No "in an interview, say" line anywhere.
- **Quality and understanding over card count.** About 12 to 18 cards.
- **Every fact is true and sourced.** Numbers come from your checked simulations or a fetched primary source, never from memory or from the plan.

## Read first

1. Your playlist's plan (table above): the series rules, the final order, and your part's entry (what to teach, the blockchain worked example, what to animate, what to simulate, links, sources). The series rules are binding, especially: **general idea first, blockchain case second**, the list of existing shorts you must not reteach, and facts about real systems need a fetched source. The plans also follow the Distributed Systems plan's series rules (`docs/distributed-systems-shorts-plan.md`, section "Series rules") except where they say otherwise.
2. `docs/shorts-blueprint.md`: YAML schema, writing style, figures, colours, animation classes (`move`, `out`, `fade`, `pop`, `up`, ...), Astro gotchas. All of it applies.
3. Finished shorts with rich animation, for voice and technique. With Foundry code: `src/content/shorts/solidity-signatures.yaml` and `solidity-proxies.yaml` with their `scripts/lang/` folders. With sims: `src/content/shorts/bc-consensus.yaml` and `src/content/shorts/bc-bft-quorums.yaml` with their `scripts/lang/` folders (nodes, messages, quorums), `src/content/shorts/bc-forks.yaml`, and from the System Design playlist `src/content/shorts/sd-withdrawals.yaml` and `src/content/shorts/sd-block-indexer.yaml` with `scripts/lang/sd-withdrawals/` and `scripts/lang/sd-block-indexer/`. Helpers worth copying: `scripts/patterns/two-pointers/figures.py` (`cell`, `row`, `ptr`, `walk`, `swap_text`, `code_window`, `caption`, `txt`).
4. The shorts your entry links to in other playlists (their YAML in `src/content/shorts/`), so you point to them correctly and do not reteach them.
5. `docs/patterns-builder-brief.md`, section "Lessons from earlier batches", and "Special cases" in `docs/problems-builder-brief.md` (`rm` with literal paths, late-appearing animations, figure names). They apply. Never use a one-letter word in a figure name (for example `not-a-law`): it silently cuts the short off at that card. Use `not-law` or `no-law` instead.

**Pointers within this playlist and the other two new ones.** The parts of all three new playlists are being built now and may not exist yet. Point to a part of your own playlist in the narration by number and idea as the plan says ("Part three showed why a transaction expires"), and to the other two new playlists by topic in speech only. **Never put** any `sol-`, `aa-` or `tk-` short in `sources`. In-text links to them are added by the lead with `scripts/lang/link-refs.py` once both shorts are committed; you do not add those. The Databases and Storage, Linux and Performance, and Applied Cryptography playlists are finished and published: link their shorts by topic like any other published short (`{ title: "Cryptography: secure hardware", url: "https://imranpollob.com/shorts/cr-secure-hardware/" }`), reading their YAML first.

**Pointers to the System Design and Distributed Systems playlists.** Both are finished and published. System Design puts ideas to work in designs; Distributed Systems teaches timeouts, retries, replication, consistency, quorums, Raft, sharding, transactions, logs and backpressure. Where your idea is used by a System Design short, point to it in one sentence **by its topic, never its part number** ("the System Design short on withdrawals uses this"), and add it to `sources` as `{ title: "System Design: withdrawals", url: "https://imranpollob.com/shorts/sd-withdrawals/" }`. Do not reteach the design. Read its YAML first so the pointer is accurate. The System Design shorts:

- `sd-approach`: How do you answer a system design question?
- `sd-estimates`: How big does the system need to be?
- `sd-load-balancing`: How does a load balancer share the work?
- `sd-caching`: Where should the cache go, and when does it lie?
- `sd-databases`: How do you choose a database?
- `sd-queues`: Why put a queue between two services?
- `sd-rate-limiting`: How does a rate limiter say no?
- `sd-api-design`: What makes an API hard to misuse?
- `sd-reliability`: How do you keep a service up when parts fail?
- `sd-observability`: How do you know what your system is doing?
- `sd-deployments`: How do you ship without breaking production?
- `sd-ledger`: How should a system store money?
- `sd-node-storage`: How does a node store state that can fork?
- `sd-node-p2p`: How does a node talk to its peers?
- `sd-rpc-gateway`: How do you serve millions of calls to blockchain nodes?
- `sd-block-indexer`: How do you index a chain that can rewrite itself?
- `sd-chain-streaming`: How do you stream live chain data to 10,000 clients?
- `sd-rollup-sequencer`: How do you design a rollup's sequencer?
- `sd-prover-network`: How do you run a proving service for a rollup?
- `sd-block-builder`: How do you build the most valuable block in time?
- `sd-withdrawals`: How does an exchange send a withdrawal safely?
- `sd-signing-service`: How do you design a wallet's signing service?
- `sd-risk-screening`: How does an exchange check whether coins are tainted?
- `sd-proof-of-reserves`: How does an exchange prove it holds your money?
- `sd-validator-fleet`: How do you run thousands of validators without getting slashed?
- `sd-payment-flow`: What happens after you tap Pay?
- `sd-token-issuer`: How does a token issuer mint and redeem?
- `sd-cross-chain-relayer`: How do you deliver a message from one chain to another?
- `sd-price-feed`: How do you build a live price feed?
- `sd-swap-router`: How does a swap find the best price across pools?
- `sd-liquidation-bot`: How does a lending market stay solvent when prices crash?
- `sd-matching-engine`: How does an exchange match buyers and sellers?
- `sd-wallet-backend`: How does a wallet app show your balance on every chain?

Distributed Systems shorts are linked the same way, by topic: `{ title: "Distributed Systems: transactions", url: "https://imranpollob.com/shorts/ds-transactions/" }`. They are: `ds-why-distributed`, `ds-partial-failure`, `ds-retries-idempotency`, `ds-delivery-semantics`, `ds-clocks`, `ds-logical-clocks`, `ds-replication`, `ds-consistency-models`, `ds-cap`, `ds-quorums`, `ds-failure-detection`, `ds-leases-fencing`, `ds-raft`, `ds-sharding`, `ds-transactions`, `ds-distributed-transactions`, `ds-logs`, `ds-backpressure`. Read the YAML of any short you point to first. Every pointer in card text to a published short also gets an in-text link: add `links: [{ text: "<exact phrase>", to: <slug> }]` to that card (see `docs/shorts-blueprint.md`, schema rules), or run `python3 scripts/lang/link-refs.py <your-slug> --write` and fix any `?` lines by hand.

Links to the Blockchain, Go, Solidity, Identity and Web App Security shorts the plan names are fine too, named by topic. Use the plan's shared cast and props (Alice, Bob, and Mallory only where an attack is shown; chain nodes N1, N2; validators V1, V2), so the series reads as one.

## The card shape

1. **Cover.** The title is the question in your plan entry. The figure hints at the idea.
2. **The hook** (1 to 2 cards). A scene and a puzzle: a credit that vanished in a power cut, a node killed mid-sync, a backup that decrypts to the wrong wallet. Then a mid-deck quiz with the prompt "Think before you tap."
3. **The general idea** (1 to 3 cards). The idea in plain terms with your playlist's generic picture (table above), so it reads outside blockchain too.
4. **The blockchain case** (most of the deck). The worked example from your plan entry carries the rest: one idea per card, each animated, synced to the words of the narration. Most cards are diagrams, not code.
5. **A walk** (1 to 2 cards): one request, one message or one failure stepped through in the blockchain case, the state changing as the narration moves.
6. **Watch out** (1 to 3 cards): the classic trap, with its source.
7. **Quiz** (3 questions, interview style) and **recap** (3 points and a tagline). The recap states the general idea, not only the blockchain case.

Reuse the same pictures and positions from card to card, so the learner sees one system, not a new picture each time.

The narration must make sense without the figures. Body text has no symbols: write numbers and operators in words ("two f plus one"). Figures can show symbols and hex.

## Numbers: every one comes from a checked simulation

"Numbers" means what a toy model of the idea does: pages read by a scan versus a B-tree, write amplification of a compactor, a Bloom filter's false-positive rate, page faults of a mapping, throughput by thread count, a tag that fails after a bit flip, a key recovered from a repeated nonce. Model the idea in a small Python sim (seeded) and assert what the cards say about it. Where a machine measurement helps, save a one-off run in your scripts folder and label it on the card as measured on one machine.

Your simulations live in `scripts/lang/<slug>/sims/` and are checked by `python3 scripts/lang/check.py <slug>`, which must print "all ok". Its docstring gives the layout:

- `sims/<name>.py` runs with the shared Python env `~/.cache/bc-venv` (Python 3.12 standard library, plus pycryptodome 4.8.0, py-ecc 8.0.0, and **solders 0.29.0** for Solana keys, transactions, PDAs and associated token accounts), from inside `sims/`, with a fixed hash seed. It must exit 0. **Assert every fact a card states** inside it: the proof length, the overlap of two quorums, the reorg that reverses a credit.
- `sims/<name>.out` (optional) holds its exact output; with it, the checker compares.
- A helper module shared by your sims goes in `sims/_<name>.py` (a leading underscore means the checker does not run it as a sim).
- `cmd/<name>.sh` with `cmd/<name>.out` for a command whose output a card shows (for example `cast keccak`), as in the Solidity shorts.
- **Solidity code** (smart accounts, tokenization) is a Foundry project in `scripts/lang/<slug>/`: `foundry.toml`, `src/*.sol`, `test/*.t.sol`; the checker links `lib/` to `~/.cache/sol-libs` itself. Use this `foundry.toml`:
  ```toml
  [profile.default]
  src = "src"
  test = "test"
  libs = ["lib"]
  solc_version = "0.8.39"
  evm_version = "prague"
  remappings = ["forge-std/=lib/forge-std/src/", "@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/", "account-abstraction/=lib/account-abstraction/contracts/"]
  ```
  `lib/` holds forge-std, OpenZeppelin Contracts 5.7.0 (`account/Account.sol`, `account/paymaster/`, `account/utils/ERC4337Utils.sol`, `EIP7702Utils.sol`, ERC-7579 utils, `utils/cryptography/SignatureChecker.sol`, `WebAuthn.sol`, `P256.sol`) and the eth-infinitism EntryPoint v0.8.0 (`account-abstraction/core/EntryPoint.sol`). For ERC-4337 tests, deploy `EntryPoint` and `vm.etch` its code at `ERC4337Utils.ENTRYPOINT_V08`. OpenZeppelin 5.7's `Account.entryPoint()` returns `ENTRYPOINT_V09` by default, so override it in your account to return `ERC4337Utils.ENTRYPOINT_V08`. For EIP-7702 use `vm.signAndAttachDelegation`. A Foundry short may also have `sims/`; the checker runs both. Every contract a card shows is shortened from tested code. `forge test` must pass with no network.
- Seed every random generator (`random.Random(7)`), and sort anything you print from a set or dict.
- **Do not install packages**, and do not use the network inside a sim. If you need a data file (the BIP-39 wordlist), download it once into `sims/`, and give its URL and SHA-256 in your report.
- **Toy models are labelled.** A design sim is a toy: say so on the card where a number comes from it ("in our toy model"). Real-world figures (page sizes, default settings, cache-line size, key and signature sizes) and real limits come from a fetched source, never from memory. Any real hash, MAC, ciphertext or signature you show must match a published test vector (the plan names them). Never hand-roll real crypto; toy-curve demos are labelled toys.
- **`figures.py` reads its numbers from your sims** (import the sim's functions, or parse its `.out`). Never retype a number into a figure.
- Protocol and product constants (a client's database engine, a kernel default, a KMS's behaviour, a standard's parameter sizes, slot timing) come from a fetched primary source. Name it in your report. If a constant changed recently, use the current value and say so.

## Your files (touch nothing else)

- `src/content/shorts/<slug>.yaml`
- `src/components/shorts/figures/<slug>/`: generated by your `figures.py`
- `scripts/lang/<slug>/`: `sims/`, optional `cmd/`, and `figures.py`
- `public/shorts/<slug>/audio/`: made by the narrate command

**Do not edit** shared files: `player.css`, `playlists.ts`, `pronunciations.json`, `scripts/lang/check.py`, the blueprint, the plans, or other shorts. If you need a pronunciation rule or a player change, put it in your report. Many rules already exist (SQL, PostgreSQL, RocksDB, API, RPC, JSON, HTTP, EIP, p99, SLO and more); check `src/components/shorts/pronunciations.json` before asking.

## Steps

1. **Sources.** Read every source in your plan entry (and any you add): check each URL returns HTTP 200 and says what your card claims. Drop a claim you cannot support. Prefer primary sources: the original papers, RFCs, NIST FIPS and SP documents, BIPs and EIPs, man pages and kernel docs, a database's or client's own docs, a vendor's or project's own incident write-up. A textbook (Petrov's *Database Internals*, *Operating Systems: Three Easy Pieces*, Gregg's *Systems Performance*) is a good secondary source.
2. **Sims.** Write them, run the checker, make them pass.
3. **YAML.** The slug, part, date and music from your assignment. `tags` as the plan says. `playlist: { id: <your playlist id>, part: <part> }`. `draft: false`. Sources: the ones you used, primary first. No source or link may point to any `sol-`, `aa-` or `tk-` short (`/shorts/sol-`, `/shorts/aa-`, `/shorts/tk-`). Links to System Design, Distributed Systems and the other published playlists are fine.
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
- No price talk, no investment advice, no token promotion. Hacks, outages and incidents are stated only as their sources state them. Never say "this is how <company> does it" unless a fetched engineering post from that company says so. Postgres, RocksDB, MDBX, `perf`, Kubernetes, KMS products and similar tools appear only as named examples of an idea, never as a walkthrough of commands, flags or settings. Every attack shown (a malicious delegation, a sponsorship drain, a replayed message) exists to teach the rule that prevents it; no step-by-step attack tooling. **Tokenization:** no legal, regulatory or investment advice; laws, pilots and named bank systems are described only as their fetched sources describe them, with "at the time of writing".
- **Close your headless Chrome before you report** (kill the Chrome you started on your CDP port, by its process id).
- **Do not break the shared dev server.** A YAML file with a bad indent, or a figure it names that does not exist yet, breaks every short page for every builder. Keep the YAML valid whenever you save it.
- Never `rm` with a variable in the path; write literal paths.
- The machine has 15 GB of RAM shared by five builders: keep only one headless Chrome and one heavy command running at a time.
