# Solana for Backend Engineers series: plan (2026-12-24)

A new playlist, **Solana for Backend Engineers** (id `solana`, slug prefix `sol-`), of 7 parts. It teaches what a backend engineer needs to **integrate** Solana: watch deposits, send withdrawals, read data, judge finality. It is not a course on writing Solana programs.

**Why it matters for the target roles.** 31 of 125 LinkedIn postings (2026-12-24) name Solana, mostly as "EVM/Solana" in backend, custody and payments roles: zerohash, Payoneer, Chainalysis, Paxos, Barclays, Blockdaemon. Supports week 5 of the focus-roles syllabus (chainwatch P3, the Solana adapter).

**What already exists, and must not be retaught:**
- `bc-solana`: parallel execution, account lists, read/write locks, hot accounts, Proof of History and its retirement.
- `sd-chain-streaming`: streaming to many clients, Geyser in passing, processed vs finalized labels.
- `cr-signature-schemes`, `cr-curves`: Ed25519.
- `bc-transaction-life`: Ethereum's lifecycle (contrast only).

## Series rules
Same as the Distributed Systems plan (`docs/distributed-systems-shorts-plan.md`), with these changes:
- **Integration view.** Every part answers "what does my service have to do differently on Solana?" The running worked example is the exchange's deposit watcher and withdrawal service, contrasted with Ethereum in one card at most.
- **Cast.** Alice and Bob are users, the exchange runs the watcher and the sender, and Mallory appears only in an attack.
- **Never invent a Solana fact.** Limits and numbers come from the fetched docs (solana.com docs, Agave source, SIMDs): the blockhash lifetime, tx size, compute limits, fees, commitment levels. Anything that changed with Alpenglow or later SIMDs says "at the time of writing" and cites the source. solana.com sometimes returns 429; use its docs on GitHub then.
- **Sims** run in Python with `solders` (installed by the lead before building) for keys, transaction layout, PDA and associated-token-account derivation. Any real chain data is saved once from a public RPC, pinned with a SHA-256 in the sim, and never fetched at check time.
- Tags `[solana, interviews, blockchain]`. `draft: false`.

## Final order and dates
Three a day after Applied Cryptography (ends 2027-01-11 06:00): 2027-01-11 12:00 to 2027-01-13 12:00 UTC.

| Part | Slug | Title | Worked example | Date (UTC) | Music |
|---|---|---|---|---|---|
| 1 | sol-accounts | Where does Solana keep everything? | Why the watcher can't just watch one address's balance | 01-11 12:00 | deep-house |
| 2 | sol-transactions | What is inside a Solana transaction? | The exchange builds and signs a withdrawal | 01-11 18:00 | focus |
| 3 | sol-expiry | Why do Solana transactions expire? | A withdrawal retry that must pay once | 01-12 06:00 | lofi-house |
| 4 | sol-fees | How do Solana fees and priority work? | Withdrawals during a busy token launch | 01-12 12:00 | marimba |
| 5 | sol-commitment | When is a Solana payment final? | The deposit credit policy | 01-12 18:00 | chillhop |
| 6 | sol-tokens | How do tokens work on Solana? | Detecting USDC deposits to many users | 01-13 06:00 | acoustic |
| 7 | sol-reading-data | How do you read Solana data at scale? | The watcher's Solana adapter | 01-13 12:00 | space-star-sequencer |

### Part 1: sol-accounts, "Where does Solana keep everything?"
**Teach.** Everything on Solana is an **account**: an address with lamports, data, an owner program and an executable flag. Programs hold no state of their own; they read and write accounts they own. Only the owner program may change an account's data or debit its lamports. Accounts pay **rent**; in practice every account must hold a rent-exempt minimum. A wallet address is a system-owned account; a token balance lives in a **different** account.
**Worked example.** The exchange's watcher, written for Ethereum, polls a user's address balance. On Solana that shows SOL only; the user's USDC sits in a separate token account owned by the Token program. Missing that misses deposits.
**Animate.** A row of account boxes with their four fields; a program box with no storage reaching into accounts it owns; a write by a non-owner bouncing off; the user's address and their token account side by side.
**Sim.** With `solders`: build account records, assert the owner rule in a toy model, compute the rent-exempt minimum for a few data sizes from the documented formula (fetch the constants).
**Links.** The Blockchain short on Solana (account lists). The Blockchain short on UTXOs and accounts.
**Sources.** solana.com docs: accounts, rent. Agave source for rent constants (fetch).

### Part 2: sol-transactions, "What is inside a Solana transaction?"
**Teach.** A transaction is signatures plus a **message**: the list of account keys (signers and writable flags first), a recent blockhash, and **instructions** (program, accounts by index, data). One transaction can hold several instructions, all or nothing. The size limit (1232 bytes, fetch) caps how many accounts fit; **versioned transactions with address lookup tables** raise it. The fee payer is the first signer.
**Worked example.** The exchange's withdrawal: a transfer plus a memo with the withdrawal ID in one atomic transaction; the hot wallet is the fee payer.
**Animate.** The message assembled field by field; instructions pointing at accounts by index; a too-big transaction overflowing the 1232-byte bar, then shrinking with a lookup table.
**Sim.** Build and serialize a legacy and a v0 transaction with `solders`; assert the byte sizes and the account ordering rules.
**Links.** Part 1. The Blockchain short on Solana.
**Sources.** solana.com docs: transactions, versioned transactions, address lookup tables.

### Part 3: sol-expiry, "Why do Solana transactions expire?"
**Teach.** Solana has no account nonce. The **recent blockhash** does two jobs: replay protection (the same signed bytes can't land twice) and **expiry** (after roughly 150 blocks, fetch, it's rejected). So a safe retry is: resend the **same signed transaction** until its blockhash expires, and only then rebuild with a fresh one, after checking the old signature didn't land. **Durable nonce accounts** replace the blockhash for offline or slow signing, such as cold-wallet approvals.
**Worked example.** The withdrawal service times out. Rebuilding at once with a new blockhash risks paying twice; resending the same bytes can't. Contrast in one card: Ethereum replaces by reusing a nonce.
**Animate.** A blockhash clock running down over a transaction; the same bytes sent three times landing once; a rebuilt copy landing as a second payment; a durable nonce for a cold signer.
**Sim.** A toy chain: random drops and delays; strategy A (rebuild on timeout) pays twice in some runs, strategy B (resend until expiry, check, then rebuild) never does. Assert the counts.
**Links.** Part 2. Distributed Systems: retries and idempotency. System Design: withdrawals.
**Sources.** solana.com docs: transaction confirmation and expiration, durable nonces; a Solana retry guide (fetch).

### Part 4: sol-fees, "How do Solana fees and priority work?"
**Teach.** A base fee per signature, plus an optional **priority fee**: a price per **compute unit** times the compute-unit limit you set. Requesting fewer units makes the same price cheaper and easier to fit. Fees are **local**: a hot account gets expensive while the rest stays cheap. Estimate from recent fees paid for the accounts you write.
**Worked example.** A busy token launch makes withdrawals stall. The fix is a compute limit sized to the transfer and a priority fee estimated for the hot-wallet account, not a global guess.
**Animate.** A fee bar split into base and priority; a compute-limit slider changing the total; a hot account's lane turning red while others stay green.
**Sim.** Compute the fees for a sample withdrawal at several unit limits and prices; assert the formula against the documented numbers (fetch the base fee and limits).
**Links.** Part 2. The Blockchain short on Solana (hot accounts). The Solidity short on gas (contrast).
**Sources.** solana.com docs: fees, compute budget, priority fees (fetch).

### Part 5: sol-commitment, "When is a Solana payment final?"
**Teach.** Time moves in **slots**; some slots are skipped and produce no block. Reads take a **commitment**: processed, confirmed or finalized. Lower commitment is faster but can be rolled back by a fork. Fetch how Alpenglow changed confirmation and finality, and say "at the time of writing".
**Worked example.** The deposit credit policy: show "pending" at processed, credit at finalized, and treat a missing slot as a gap, not an error.
**Animate.** A slot line with a skipped slot; a short fork at processed folding away; a deposit's status stepping through the levels.
**Sim.** A toy slot stream with skips and a one-slot fork; assert that crediting at finalized never reverses and crediting at processed sometimes does.
**Links.** Part 1. The Blockchain shorts on finality and forks. System Design: chain streaming and block indexing.
**Sources.** solana.com docs: commitment levels; the Alpenglow SIMD or announcement (fetch).

### Part 6: sol-tokens, "How do tokens work on Solana?"
**Teach.** One **mint** account per token, and one **token account** per holder per mint. The **associated token account** (ATA) is a token account at an address derived from the owner and the mint, a **program-derived address** (PDA): an address with no private key, found by hashing. Sending to a user who has no ATA needs it created, which costs rent. **Token-2022** adds extensions (transfer fees, hooks) that change what a transfer does.
**Worked example.** Detecting USDC deposits: derive each user's ATA and watch those, not the user addresses. A sender that transfers to the owner address instead of the ATA fails; a transfer-fee token credits less than was sent.
**Animate.** Owner + mint hashed into the ATA address; a PDA marked "no key"; a transfer creating the ATA first; a fee token delivering 99 of 100.
**Sim.** Derive ATAs with `solders` for sample owners and the USDC mint; assert them against a known ATA from the docs or a saved RPC response (pinned).
**Links.** Parts 1 and 5. The Solidity short on ERC-20 tokens (contrast). The Blockchain short on exchange deposits.
**Sources.** solana.com docs: tokens, PDAs, associated token accounts; Token-2022 extensions docs.

### Part 7: sol-reading-data, "How do you read Solana data at scale?"
**Teach.** Polling `getSignaturesForAddress` per address doesn't scale and pages backwards. Read **block by block** (`getBlock` per slot, skipping empty slots) or stream with a **Geyser** plugin. Failed transactions still pay fees and appear in blocks; parse balances from pre/post token balances, not instruction guesses.
**Worked example.** chainwatch's Solana adapter behind the same chain interface as Ethereum: follow slots, map commitment to statuses, credit from post-token-balance changes.
**Animate.** One poll per address multiplying into a wall of calls; one block read serving all addresses; a failed transaction marked "fee paid, nothing moved".
**Sim.** From a saved, pinned `getBlock` response: extract deposits for watched ATAs from pre/post token balances; assert the found amounts.
**Links.** Parts 5 and 6. System Design: chain streaming, block indexing, RPC gateways.
**Sources.** solana.com RPC docs (getBlock, getSignaturesForAddress, commitment); Geyser plugin docs (fetch).
