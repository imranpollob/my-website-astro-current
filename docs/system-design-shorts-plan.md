# System Design series: plan (2026-12-22)

A new playlist, **System Design** (id `system-design`), of 33 parts. Parts 1 to 12 are the building blocks; parts 13 to 33 are design problems from the field the job tracker targets: blockchain infrastructure and payments. The design problems cover every hiring category in `~/Coding/blockchain-ecosystem/` (nodes, data and indexing, rollups and proving, block building, exchanges and custody, staking, payments and token issuers, bridges, trading and lending), and include the design questions named in its `prep/` briefings. The large employers in the tracker (Coinbase, Robinhood, Stripe, Kraken, Jump) hire through coding rounds plus a system design round (`~/Coding/blockchain-ecosystem/docs/job-market-summary.md`, section 6). The roadmap's own checkpoint is "design an exchange's ETH deposit service on a whiteboard".

The shorts are **conceptual explainers**, not a course in any tool or cloud. Each part teaches one idea or one design, the trade-off behind it, and the classic trap, with animated diagrams doing most of the teaching. Products (Nginx, Redis, Kafka, Kubernetes) appear only as named examples of an idea. Numbers come from small Python simulations that the checker runs.

This playlist is **built before** the Distributed Systems playlist (`docs/distributed-systems-shorts-plan.md`), which goes deeper into the ideas these designs use. That playlist does not exist yet, so each part here must stand on its own (see the rule below).

## Series rules

- **One idea per part, built from earlier parts.** Each part names the earlier part it builds on in one sentence and never reteaches it. Later parts are not named, except as "a later part".
- **Distributed Systems shorts do not exist yet.** Where an entry below names "the Distributed Systems short on ...", that short is not built. Do not link it or name it. Instead, explain the idea the design needs in one card (an idempotency key, a fencing token, a quorum, a log with offsets), in plain words with a small picture, and move on. These are the ideas the entries lean on, for reference only: `ds-retries-idempotency`, `ds-delivery-semantics`, `ds-replication`, `ds-consistency-models`, `ds-quorums`, `ds-leases-fencing`, `ds-sharding`, `ds-transactions`, `ds-distributed-transactions`, `ds-logs`, `ds-backpressure`.
- **Point to the other playlists' shorts instead of reteaching them.** Name another playlist's short by its topic, never by its part number ("the Blockchain short on finality"). These exist and can be linked:
  - Blockchain: `bc-merkle-trees` (proof of reserves), `bc-state-root` and `bc-solana` (node state), `bc-rollups`, `bc-rollup-proofs`, `bc-zero-knowledge` and `bc-data-availability` (rollups and proving), `bc-pbs` (block building), `bc-stablecoins` (issuers and liquidations), `bc-utxo-accounts` (tracing coins), `bc-bridges` and `bc-bridge-hacks` (cross-chain messages), `bc-proof-of-stake` and `bc-staking-risks` (validators and slashing), `bc-forks` (reorgs), `bc-finality`, `bc-nodes`, `bc-transaction-life` (nonces and fees), `bc-key-custody` (hot and cold keys, multisig, threshold signatures), `bc-exchange-deposits` (counting a deposit).
  - Solidity: `solidity-mev` (front-running and sandwiches), `solidity-vaults` (share pricing).
  - Go: `go-json-rpc` (talking to a node), `go-reorg-safe`, `go-worker-pool`, `go-observability`, `go-postgres`.
  - Identity and Access: `secrets-management`, `least-privilege`, `jwt`. Web App Security: `tls`, `threat-modeling`.
  Links use `https://imranpollob.com/shorts/<slug>/`.
- **Every design part follows the interview frame**, one or two cards each: requirements (what it must do, and how fast or how safe), estimates (how big), a first simple design, the bottleneck or failure that breaks it, the improved design, and the trade-off you would name out loud. Part 1 teaches the frame; later parts use it without explaining it again.
- **Designs are reasonable designs, not a company's real architecture.** Never say "this is how Coinbase does it" unless a fetched engineering post from that company says so. Company docs (Stripe's API docs, Chainlink's data feed docs, Coinbase Exchange's API docs) can be cited for what a product promises to its users.
- **Shared cast.** Users are Alice and Bob. Services are named for what they do (API, ledger, signer, indexer), never invented product names. An attacker, where one is needed, is Mallory.
- **Shared vocabulary.** Use the Distributed Systems series' words, plus: client, service, load balancer, cache, hit rate, queue, worker, shard, replica, SLO, p99 latency, idempotency key, ledger, entry, hot wallet, cold wallet.
- **Estimates are labelled as estimates.** Back-of-envelope numbers (users, requests per second, bytes per row) are made up for the example and say so on the card. Latency figures (memory versus disk versus network) need a cited source, or "roughly".
- **Facts about chains that change with upgrades need a fetched primary source** (block times, finality times, fee rules), as in the Blockchain series.
- **Interview focus without an interview line.** The quiz asks what an interviewer would ask (a follow-up, a failure case, a trade-off). The recap has no "in an interview, say" line.
- Tags: `[system-design, interviews]`, plus `blockchain` on parts 13 to 25 and 27 to 33, and `payments` on parts 12, 26 and 27.
- `draft: false`.

## Final order

Three parts a day from 2026-12-13 to 12-23, in hours no other short uses: 12-13 after the last Blockchain part (09:00, 15:00, 21:00), 12-14 to 12-19 at 06:00, 12:00 and 18:00, then around the NeetCode shorts on 12-20 (06:00, 09:00, 18:00), 12-21 (02:00, 19:00, 22:00) and 12-22 (10:00, 14:00, 18:00), and 12-23 at 06:00, 12:00 and 18:00.

| Part | Slug | Title | Date (UTC) | Music |
|---|---|---|---|---|
| 1 | sd-approach | How do you answer a system design question? | 12-13 09:00 | zen-lullaby-gears |
| 2 | sd-estimates | How big does the system need to be? | 12-13 15:00 | acoustic |
| 3 | sd-load-balancing | How does a load balancer share the work? | 12-13 21:00 | chillhop |
| 4 | sd-caching | Where should the cache go, and when does it lie? | 12-14 06:00 | deep-house |
| 5 | sd-databases | How do you choose a database? | 12-14 12:00 | focus |
| 6 | sd-queues | Why put a queue between two services? | 12-14 18:00 | lofi-house |
| 7 | sd-rate-limiting | How does a rate limiter say no? | 12-15 06:00 | marimba |
| 8 | sd-api-design | What makes an API hard to misuse? | 12-15 12:00 | space-star-sequencer |
| 9 | sd-reliability | How do you keep a service up when parts fail? | 12-15 18:00 | zen-lullaby-gears |
| 10 | sd-observability | How do you know what your system is doing? | 12-16 06:00 | acoustic |
| 11 | sd-deployments | How do you ship without breaking production? | 12-16 12:00 | chillhop |
| 12 | sd-ledger | How should a system store money? | 12-16 18:00 | deep-house |
| 13 | sd-node-storage | How does a node store state that can fork? | 12-17 06:00 | focus |
| 14 | sd-node-p2p | How does a node talk to its peers? | 12-17 12:00 | lofi-house |
| 15 | sd-rpc-gateway | How do you serve millions of calls to blockchain nodes? | 12-17 18:00 | marimba |
| 16 | sd-block-indexer | How do you index a chain that can rewrite itself? | 12-18 06:00 | space-star-sequencer |
| 17 | sd-chain-streaming | How do you stream live chain data to 10,000 clients? | 12-18 12:00 | zen-lullaby-gears |
| 18 | sd-rollup-sequencer | How do you design a rollup's sequencer? | 12-18 18:00 | acoustic |
| 19 | sd-prover-network | How do you run a proving service for a rollup? | 12-19 06:00 | chillhop |
| 20 | sd-block-builder | How do you build the most valuable block in time? | 12-19 12:00 | deep-house |
| 21 | sd-withdrawals | How does an exchange send a withdrawal safely? | 12-19 18:00 | focus |
| 22 | sd-signing-service | How do you design a wallet's signing service? | 12-20 06:00 | lofi-house |
| 23 | sd-risk-screening | How does an exchange check whether coins are tainted? | 12-20 09:00 | marimba |
| 24 | sd-proof-of-reserves | How does an exchange prove it holds your money? | 12-20 18:00 | space-star-sequencer |
| 25 | sd-validator-fleet | How do you run thousands of validators without getting slashed? | 12-21 02:00 | zen-lullaby-gears |
| 26 | sd-payment-flow | What happens after you tap Pay? | 12-21 19:00 | acoustic |
| 27 | sd-token-issuer | How does a token issuer mint and redeem? | 12-21 22:00 | chillhop |
| 28 | sd-cross-chain-relayer | How do you deliver a message from one chain to another? | 12-22 10:00 | deep-house |
| 29 | sd-price-feed | How do you build a live price feed? | 12-22 14:00 | focus |
| 30 | sd-swap-router | How does a swap find the best price across pools? | 12-22 18:00 | lofi-house |
| 31 | sd-liquidation-bot | How does a lending market stay solvent when prices crash? | 12-23 06:00 | marimba |
| 32 | sd-matching-engine | How does an exchange match buyers and sellers? | 12-23 12:00 | space-star-sequencer |
| 33 | sd-wallet-backend | How does a wallet app show your balance on every chain? | 12-23 18:00 | zen-lullaby-gears |

The date field is `2026-12-DDTHH:MM:00Z`.

---

## Building blocks

### Part 1: sd-approach, "How do you answer a system design question?"

**Teach.** A design question is open on purpose: the interviewer wants to see how you narrow it down and reason. The frame: clarify **functional requirements** (what it does) and **non-functional** ones (scale, latency, availability, consistency, cost). Estimate the size. Sketch the API and data model. Draw a simple high-level design. Find its bottleneck and deepen one or two parts. Name the trade-offs and what you would do next. The traps: jumping to boxes before requirements, designing for a billion users when you were asked about a thousand, and picking a technology without saying why.

**Animate.** A blank whiteboard filling in the frame's order: a requirements list, a few numbers, an API line, three boxes and arrows, one box zooming open for the deep dive, and a trade-off scale at the end. A second board where the boxes come first and the design has to be torn up when a requirement surfaces.

**Sim.** None needed. A small table of time per step in a 45-minute interview, labelled as a suggestion.

**Sources.** Google SRE book, chapter "Non-Abstract Large System Design" (sre.google). AWS Well-Architected Framework, pillars overview (aws.amazon.com/architecture/well-architected). Both are named as the source of the requirement categories, not of the interview frame itself.

### Part 2: sd-estimates, "How big does the system need to be?"

**Teach.** Back-of-envelope numbers decide the design: one database or many, caching or not. From daily active users and actions per user, get average requests per second, then peak (often a few times the average). From bytes per record and records per day, get storage per year. Compare against what one machine can do. Latency orders of magnitude: memory reads are far faster than an SSD read, which is far faster than a cross-continent round trip. Rounding to powers of ten is fine: the goal is the right order of magnitude.

**Animate.** A calculator chain: 10 million users × 20 actions a day ÷ 86,400 seconds is about 2,300 a second, then ×3 at peak. Storage blocks stacking up per year. A latency ladder with each rung ten or a hundred times longer than the one before.

**Sim.** Compute the worked example and assert the rounded results. Storage per year for a toy transactions table. Latency ladder values taken from a cited source, with the ratios computed.

**Links.** Part 1.

**Sources.** Jeff Dean, "Numbers Everyone Should Know" (as published in his talks; cite a reputable copy and say "roughly"). Colin Scott's interactive "Latency Numbers Every Programmer Should Know" (colin-scott.github.io), which updates the figures by year. Google SRE book, "Non-Abstract Large System Design", for an estimation example.

### Part 3: sd-load-balancing, "How does a load balancer share the work?"

**Teach.** Put many copies of a **stateless** service behind one address, and a load balancer spreads requests across them. Layer 4 balancing routes connections by address and port. Layer 7 balancing reads the request (path, header) and can route by it. Strategies: round robin, least connections, and the power of two random choices. **Health checks** take a dead or slow copy out of rotation. Sticky sessions tie a user to one copy and make scaling and failover harder, which is why state belongs in a shared store, not on the server. The balancer itself must not be a single point of failure.

**Animate.** Requests flowing through a balancer to four servers. One server slowing down: round robin keeps feeding it and its queue grows, while least connections steers around it. A health check failing and the server greying out. A sticky user stranded when their server dies.

**Sim.** Four servers, one of them 5× slower. Compare round robin, least connections and two random choices: p99 latency from a toy queue model. Assert least connections and two choices beat round robin.

**Links.** The Distributed Systems short on backpressure.

**Sources.** Envoy proxy docs, load balancing overview (envoyproxy.io). Mitzenmacher, "The Power of Two Choices in Randomized Load Balancing" (2001). AWS Elastic Load Balancing docs on health checks, as a named example. NGINX docs on load-balancing methods, as a named example.

### Part 4: sd-caching, "Where should the cache go, and when does it lie?"

**Teach.** A cache keeps answers close so the slow source is asked less. The hit rate decides the gain: average latency = hit rate × cache time + miss rate × source time. Placement: in the client, at a CDN, in front of a service, inside the service. Patterns: cache-aside (read through on a miss) and write-through. A cache can lie: stale data after a write, so you need expiry (TTL) or invalidation. The **thundering herd**: a popular key expires and thousands of requests hit the source at once. Fixes are request coalescing, leases and jittered expiry. Don't cache what must be exact (a balance used to approve a withdrawal).

**Animate.** Requests hitting a cache box; hits bouncing straight back, misses travelling on to a slow database. A hit-rate dial and the average latency moving with it. A popular key expiring and a flood of misses hitting the database; with coalescing, one request goes through while the rest wait for it.

**Sim.** Average latency at hit rates from 50% to 99% for given cache and source times. A stampede toy: database load when a hot key expires, with and without coalescing (assert one fetch with coalescing).

**Links.** The Distributed Systems short on consistency models (stale reads).

**Sources.** Nishtala and others, "Scaling Memcache at Facebook" (NSDI 2013), sections on leases and thundering herds. AWS whitepaper, "Database Caching Strategies Using Redis" (caching patterns). Mozilla MDN, "HTTP caching", for client and CDN caching.

### Part 5: sd-databases, "How do you choose a database?"

**Teach.** Start from the access patterns, not the brand: what you read, what you write, how often, and what must be consistent. An index turns a full scan into a quick lookup, and costs extra work on every write. Relational databases give joins, constraints and transactions, the default for money and anything with relationships. Key-value stores are fast and simple for lookups by key. Wide-column stores are built for huge write volumes partitioned by key. Time-series stores suit metrics and price ticks. Scale reads with replicas, and writes with sharding, both from the Distributed Systems playlist. The trap: picking a database for scale you don't have and losing transactions you do need.

**Animate.** A query scanning every row versus jumping through an index. Four shelves, each shaped for one access pattern, with example workloads sliding onto the right shelf: balances to relational, sessions to key-value, ticks to time-series. A read replica and a shard added to the relational shelf.

**Sim.** Rows touched for a lookup with and without an index (a toy B-tree depth for a million rows, about 3 levels at a fan-out of a few hundred) versus a full scan. Write cost with 0, 1 and 3 indexes in a toy model.

**Links.** The Distributed Systems shorts on replication, sharding and transactions.

**Sources.** PostgreSQL docs, "Indexes" chapter. Use The Index, Luke (use-the-index-luke.com) on how B-tree indexes work. Chang and others, "Bigtable: A Distributed Storage System for Structured Data" (OSDI 2006), for the wide-column model.

### Part 6: sd-queues, "Why put a queue between two services?"

**Teach.** A queue lets a service accept work now and do it later: the API answers fast while workers send the email, sign the transaction or update the index. It smooths bursts, and lets each side scale and fail on its own. The costs: delivery is at least once, so workers must be idempotent. Order may not hold. Failures need a **dead-letter queue** so one bad message doesn't block the rest. Watch the queue's age, not just its length, because a growing backlog is an outage in slow motion.

**Animate.** An API handing jobs to a queue and replying at once; workers pulling jobs at their own pace. A burst filling the queue, then draining. One poisoned message failing again and again until it moves to the dead-letter shelf. An age meter turning red as the backlog grows.

**Sim.** A burst of jobs against a fixed worker count: queue length and oldest-job age over time. A poison message with and without a retry limit plus dead-letter queue (assert the rest drain only with the limit).

**Links.** The Distributed Systems shorts on delivery semantics, logs and backpressure.

**Sources.** AWS SQS docs on dead-letter queues and visibility timeout, as a named example. RabbitMQ docs on acknowledgements, as a named example. AWS Builders' Library, "Avoiding insurmountable queue backlogs".

### Part 7: sd-rate-limiting, "How does a rate limiter say no?"

**Teach.** A rate limiter protects a service from overload and abuse by capping each client. The **token bucket**: tokens drip in at a steady rate up to a burst size, and each request spends one or is refused. A fixed window is simple but lets a double burst through at the boundary. A sliding window smooths that. Across many servers, the count lives in a shared store, or each server gets a share of the limit. Say no clearly: HTTP 429 with a Retry-After header. Limit by API key, by user, and by IP, because each stops a different abuse. The same counters often bill customers too (an RPC provider selling credits): **metering** records each call as a usage event with an id, so a retried event is counted once, then sums events into each customer's bill. Limits can run on fast approximate counters, but the bill must be exact, so the two are kept apart.

**Animate.** A bucket filling with tokens at a steady drip; requests taking tokens; a burst emptying the bucket and the next requests bouncing with 429. A fixed window letting two bursts through either side of a boundary, and the sliding window catching it. Usage events flowing from many servers into a meter, a duplicate event dropped, and the total landing on a customer's invoice.

**Sim.** A token bucket with rate r and burst b over a bursty request stream: accepted count matches the bucket formula. The fixed-window boundary burst: assert up to 2× the limit gets through in a short span, and that the sliding window caps it. A metering toy with duplicated and delayed usage events: assert each customer's billed total equals the true call count.

**Links.** Part 3. The Distributed Systems short on backpressure.

**Sources.** Stripe blog, "Scaling your API with rate limiters". RFC 6585 (HTTP status 429). Envoy docs, global and local rate limiting, as a named example. Google Cloud Architecture Center, "Rate-limiting strategies and techniques". Stripe docs on usage-based billing (meters and meter events), as a named example of metering.

### Part 8: sd-api-design, "What makes an API hard to misuse?"

**Teach.** An API is a promise other engineers build on, so design it to be hard to misuse. Make unsafe operations retry-safe with **idempotency keys** (from the Distributed Systems short on idempotency). Paginate with **cursors**, not page numbers, so new rows don't shift results. Return clear errors and say which ones are worth retrying. Version the API so old clients keep working. **Webhooks** for events: sign each one so receivers can check it really came from you, retry with backoff, and expect receivers to dedupe. Long jobs return a status to poll instead of hanging the request.

**Animate.** Page-number pagination showing a row twice when a new one arrives, and skipping a row when one is removed; a cursor carrying on cleanly. A webhook travelling to a receiver with a signature stamp; a forged one without a valid stamp being rejected; a failed delivery retried later and deduped.

**Sim.** Page-number versus cursor pagination over a list with inserts and removals between pages: count repeated rows (from inserts) and skipped rows (from removals) (assert zero with cursors). Webhook signature check with HMAC-SHA256: valid passes, a one-byte change fails.

**Links.** The Distributed Systems short on retries and idempotency.

**Sources.** Stripe API docs: "Idempotent requests", "Pagination", "Webhooks: check signatures", "Versioning". Google API Improvement Proposals (aip.dev): AIP-158 (pagination) and AIP-155 (request identification). RFC 2104 (HMAC).

### Part 9: sd-reliability, "How do you keep a service up when parts fail?"

**Teach.** Decide how reliable you need to be, and measure it. An **SLI** is what you measure (successful requests, fast enough). An **SLO** is the target (99.9% over 30 days). The **error budget** is the allowed failure (about 43 minutes a month at 99.9%), which you spend on launches and risk. Availability multiplies along a chain of dependencies: five services at 99.9% each give about 99.5%. The tools: redundancy across zones, timeouts on every call, retries with budgets, circuit breakers, bulkheads (separate pools so one slow dependency can't eat every thread), and graceful degradation (show cached prices rather than nothing).

**Animate.** An SLO gauge and an error budget bar draining with each incident. A chain of five dependencies, the overall availability shrinking as the chain grows. One slow dependency eating every worker thread, then bulkheads containing it to one pool. A degraded page showing cached data with a "prices delayed" note.

**Sim.** Error budget minutes per month for 99%, 99.9% and 99.99%. Serial availability for chains of 1 to 10 services. A thread-pool toy: share of requests failing with a shared pool versus bulkheads when one dependency hangs.

**Links.** The Distributed Systems shorts on partial failure and backpressure.

**Sources.** Google SRE book: "Service Level Objectives" and "Embracing Risk". Google SRE workbook, "Implementing SLOs". Michael Nygard, "Release It!" (bulkheads, circuit breakers), or Martin Fowler's "CircuitBreaker" article. AWS Builders' Library, "Static stability using Availability Zones".

### Part 10: sd-observability, "How do you know what your system is doing?"

**Teach.** Three signals: **metrics** (cheap numbers over time, for dashboards and alerts), **logs** (detailed events, for digging in) and **traces** (one request's path across services, for finding where time goes). Watch the four golden signals: latency, traffic, errors, saturation. Use percentiles, not averages: the p99 is what the unluckiest users feel, and a fan-out to many services makes that tail common. Alert on symptoms users feel (SLO burn), not on every cause. A chain-specific signal: how far your node or indexer lags behind the chain's head.

**Animate.** A dashboard of four golden-signal panels. An average latency line looking calm while the p99 line spikes. A trace as a waterfall of spans, with one slow database call standing out. A block-lag gauge drifting up as an indexer falls behind.

**Sim.** Latency samples with a heavy tail: the mean versus p50, p99 and p99.9. Fan-out: the chance a request touching 100 servers hits at least one p99-slow server (1 − 0.99^100, about 63%).

**Links.** The Go short on seeing inside a Go service (instrumentation in code). Part 9.

**Sources.** Google SRE book, "Monitoring Distributed Systems" (the four golden signals). Dean and Barroso, "The Tail at Scale" (CACM 2013). OpenTelemetry docs, signals overview (opentelemetry.io).

### Part 11: sd-deployments, "How do you ship without breaking production?"

**Teach.** Most outages start with a change, so make changes small, gradual and reversible. A **rolling** deploy replaces copies a few at a time. **Blue-green** runs the new version beside the old and switches traffic at once, with an instant switch back. A **canary** sends a small share of traffic to the new version and compares its errors and latency before going wider. **Feature flags** separate shipping code from turning it on. Database changes go **expand, migrate, contract**: add the new column, write both, backfill, switch reads, then drop the old one, so every step works with both versions of the code. Health checks gate each step.

**Animate.** Ten server icons switching colour two at a time. A canary slice of traffic going to the new version; its error line rising; traffic snapping back. A table gaining a new column, both versions writing it, the old column fading last.

**Sim.** A canary at 5% with a bad build whose error rate is 3× the baseline: requests until a simple statistical check flags it, versus the users hurt by a full rollout in the same time.

**Links.** Parts 9 and 10.

**Sources.** Google SRE book, "Release Engineering". Google SRE workbook, "Canarying Releases". Martin Fowler: "BlueGreenDeployment", "CanaryRelease", "FeatureToggle" (Pete Hodgson) and "ParallelChange" (expand and contract) on martinfowler.com. Kubernetes docs on rolling updates, as a named example.

### Part 12: sd-ledger, "How should a system store money?"

**Teach.** Never store money as one balance that gets overwritten. Use a **double-entry ledger**: every movement is a transaction of entries that sum to zero (Alice −5, Bob +5). Entries are append-only: corrections are new entries, never edits. A balance is the sum of entries (cached, but always rebuildable). Amounts are integers in the smallest unit (cents, wei, satoshis), never floats. Postings carry idempotency keys so a retry can't post twice. Reconciliation compares the ledger with the outside world (the bank, the chain) and flags differences.

**Animate.** A balance being overwritten and a concurrent update vanishing. The same transfer as two entries, debit and credit, summing to zero. A correction arriving as a new reversing entry, not an edit. A float sum drifting by a fraction of a cent. A reconciliation table with one mismatched row lighting up.

**Sim.** A toy ledger: random transfers; assert entries sum to zero per transaction and that rebuilt balances match cached ones. Float versus integer: summing 0.1 ten times. A retried posting with an idempotency key posts once.

**Links.** The Distributed Systems shorts on transactions and idempotency.

**Sources.** Modern Treasury, "Accounting for Developers" (moderntreasury.com/journal). Square Engineering, "Books: an immutable double-entry accounting database service". Python docs, "Floating Point Arithmetic: Issues and Limitations" (docs.python.org).

## Design problems: inside the node

### Part 13: sd-node-storage, "How does a node store state that can fork?"

**Teach.** A node keeps two very different kinds of data: history (blocks and receipts, append-only, read rarely) and state (every account's current balance and storage, read and written constantly). State is the hard part, because until a block is final there can be several competing versions of it, one per fork. One design: keep each account version tagged with the slot or block that wrote it, read through an in-memory index to the newest version on your fork, and clean up old versions once a block is rooted (final). Another design keeps state in a Merkle trie so every block commits to a root, at the cost of slower reads, so clients add a flat snapshot beside the trie for fast reads. Fast restarts come from snapshots: load a recent snapshot instead of replaying the chain from the start. Full nodes prune old state, and archive nodes keep every version.

**Animate.** Two shelves: history as a growing stack of blocks, state as a table of accounts. A fork at slot 100: Alice's account with two versions, one per branch, and the index pointing each branch to its own version. The fork resolving, the losing version swept away, and the winning one marked rooted. A node restarting twice: once replaying from block zero (a long progress bar), once loading a snapshot (a short one).

**Sim.** A toy versioned account store over a chain with forks: reads on each branch return that branch's values (assert against a naive full copy per branch), and cleanup after rooting keeps exactly one version per account. Startup time in a toy cost model: full replay versus snapshot plus the blocks since.

**Links.** Part 5. The Blockchain shorts on the state root, forks and Solana. The Distributed Systems short on sharding.

**Sources.** Anza or Agave docs on the accounts database, snapshots and rooted slots (docs.anza.xyz, verify the current design). ethereum.org, "Merkle Patricia Trie" and "Nodes and clients" (pruning, archive nodes). Geth docs on the snapshot acceleration structure and path-based state storage, as named examples. RocksDB wiki, "RocksDB Overview" (log-structured merge trees), as the storage engine idea.

### Part 14: sd-node-p2p, "How does a node talk to its peers?"

**Teach.** A node needs two kinds of conversation. **Gossip** for news that everyone needs at once (new blocks, new transactions, votes): push it to a few peers, who push it on. **Request and response** for catching up (give me blocks 500 to 600, give me this piece of state). Finding peers: a discovery protocol keeps a table of nodes and their addresses. Protection: a node faces strangers, so it limits each peer's bandwidth and requests, scores peers by usefulness, drops peers that send junk, and keeps enough distinct peers that no one attacker can surround it (an eclipse attack). Sync modes trade trust for speed: replay every block, or fetch recent state with proofs and check it against a header.

**Animate.** A node at the centre of a web of peers. A new block arriving and spreading outward in rings (gossip). A new node asking one peer for a range of old blocks and receiving them in batches (request and response). A spammy peer's score falling until it is cut off, and a fresh peer taking its place. An attacker's nodes trying to fill every slot around a victim, and a peer-diversity rule keeping some honest ones.

**Sim.** Gossip to a mesh of peers versus flooding to every peer: messages per node per block, and time for the block to reach 99% of a toy network. A peer scorer over honest, slow and spammy peers: assert the spammy ones are dropped within a bound.

**Links.** Part 7. The Blockchain short on nodes. The Distributed Systems short on failure detection and gossip.

**Sources.** libp2p gossipsub specification, including peer scoring in version 1.1 (github.com/libp2p/specs). Ethereum consensus specs, p2p interface (gossip topics and request/response methods). devp2p docs for the execution layer (github.com/ethereum/devp2p), including discv5 discovery. Heilman and others, "Eclipse Attacks on Bitcoin's Peer-to-Peer Network" (USENIX Security 2015).

## Design problems: serving chain data

### Part 15: sd-rpc-gateway, "How do you serve millions of calls to blockchain nodes?"

**Teach.** Apps talk to chains through JSON-RPC calls to nodes, and node providers sit in front of many nodes. Requirements: high request volume, low latency, correct answers, and many customers with their own limits. A pool of nodes behind a gateway. Route by method: archive-only calls (old state) go to archive nodes, sending a transaction goes to well-connected nodes. Health means more than "up": a node that is several blocks behind the head serves stale answers, so track block lag. Cache by block: an answer for a finalized block never changes, while "latest" changes every block. Per-key rate limits (Part 7) and fan-out of new-block subscriptions over WebSockets.

**Animate.** Requests entering a gateway and fanning out to nodes. One node's block height falling behind and the gateway routing around it. A call for an old block going to the archive node. A cached response for a finalized block served instantly, while a "latest" call misses.

**Sim.** Nodes with random lag: share of stale answers with plain round robin versus lag-aware routing (assert near zero with a lag limit). Cache hit rate for a toy request mix by block tag.

**Links.** Parts 3, 4 and 7. The Blockchain shorts on nodes and finality. The Go short on talking to a node.

**Sources.** Ethereum JSON-RPC specification (ethereum.github.io/execution-apis). ethereum.org, "Nodes and clients" (full versus archive nodes). ethereum.org on block tags (latest, safe, finalized). One node provider's public docs on rate limits or archive access (Alchemy, QuickNode or Helius), as a named example.

### Part 16: sd-block-indexer, "How do you index a chain that can rewrite itself?"

**Teach.** An indexer turns blocks into queryable tables (transfers by address, events by contract). Two modes: **backfill** history in parallel ranges, and **follow the head** one block at a time. The hard part is reorgs: store each block's hash and parent hash. When a new block's parent doesn't match, walk back to the common ancestor, undo the rows from the orphaned blocks, and apply the new ones. Writes keyed by block hash make replays idempotent. Downstream readers choose: fast data from the head that may change, or final data behind a finality watermark. Publish changes on a log so other services can follow.

**Animate.** A conveyor of blocks feeding tables. A fork: block 101's parent hash not matching, the indexer stepping back to 100, rows for the old 101 struck out, and the new 101 and 102 applied. A watermark line marking where data becomes final. Backfill workers filling ranges in parallel behind the head follower.

**Sim.** A toy chain with random reorgs up to depth 3: the indexer's tables after each step must equal a fresh rebuild from the current canonical chain (assert at every step).

**Links.** The Blockchain shorts on forks and finality. The Go shorts on reorg-safe code and on fetching a million blocks. The Distributed Systems short on logs.

**Sources.** ethereum.org, "Blocks" and finality block tags. The Graph docs on how indexing handles chain reorganisations (thegraph.com/docs). Bitcoin developer guide on block chain reorganisation (developer.bitcoin.org).

### Part 17: sd-chain-streaming, "How do you stream live chain data to 10,000 clients?"

**Teach.** Many apps want account and transaction updates the moment they happen, and polling an RPC node for each one doesn't scale. Requirements: low latency, per-client filters (only these accounts, only this program), no lost updates, and survival when a client disconnects. Design: one ingest stream from the node (Solana's Geyser plugin interface is one source; Ethereum's `eth_subscribe` is another), into an internal log with offsets (Part 6 and the Distributed Systems short on logs), then a fan-out layer that matches each update against client filters. Slow clients get a bounded buffer per connection: once it fills, they are dropped and must reconnect, rather than slowing everyone. A client reconnects with its last offset and replays what it missed. Updates from blocks that aren't final carry their commitment level, so clients can wait for final ones.

**Animate.** A node's firehose entering a log, then splitting into thousands of thin client streams through filters. One slow client's buffer filling and its connection closing while every other stream flows. The same client reconnecting with "offset 4,812" and receiving the gap. An update tagged "processed" then "confirmed" then "finalized" as its block settles.

**Sim.** A fan-out toy with 10,000 clients, random filters and a few slow consumers: delivery latency for fast clients with and without per-client bounded buffers (assert the fast clients are unaffected when buffers are bounded). Reconnect with replay from an offset: assert no gaps and no duplicates.

**Links.** Parts 6, 15 and 16. The Distributed Systems shorts on logs and backpressure. The Blockchain short on Solana.

**Sources.** Agave docs on the Geyser plugin interface (verify the current docs location). Solana docs on commitment levels (processed, confirmed, finalized). Ethereum JSON-RPC pub/sub (`eth_subscribe`) docs. Helius docs on its streaming products, as a named example of what a provider offers.

## Design problems: rollups and block building

### Part 18: sd-rollup-sequencer, "How do you design a rollup's sequencer?"

**Teach.** A rollup's sequencer takes users' transactions, orders them, runs them, and gives users a fast "soft" confirmation. Then a batcher posts the data to the main chain, where it becomes as safe as that chain's finality (the Blockchain shorts on rollups and sequencers). Requirements: confirmations in well under a second, a strict order, no lost transactions, and users must still get in if the sequencer censors them or dies. Design: a mempool and ordering policy (first come, first served or fee-based), execution, a batcher that compresses and posts data (blob space on Ethereum), and a forced-inclusion path through the main chain. High availability: one active sequencer with standbys and a leader-election step (the Distributed Systems short on Raft), so a crash never leaves two sequencers or none. The trap: a soft confirmation is a promise from one operator, not finality.

**Animate.** Transactions entering a sequencer and getting instant ticks. Batches compressing and dropping onto the main chain, each turning from "soft" to "posted" to "final". The active sequencer crashing and a standby taking over under a new term. Mallory's sequencer ignoring Alice's transaction, and Alice sending it through the main chain's inbox instead.

**Sim.** A sequencer pipeline toy: soft-confirmation latency, batch size versus posting cost (bytes per batch from a toy compression ratio, labelled), and time from soft to final. Failover with a leader-election rule: assert at most one active sequencer per term.

**Links.** Part 14. The Blockchain shorts on rollups, sequencers and data availability. The Distributed Systems short on Raft.

**Sources.** Optimism docs on the sequencer, batcher and op-conductor (docs.optimism.io). Arbitrum docs on the sequencer and the delayed inbox (docs.arbitrum.io). ZKsync docs on its sequencer, as a third named example. EIP-4844 (blobs).

### Part 19: sd-prover-network, "How do you run a proving service for a rollup?"

**Teach.** A zero-knowledge rollup must produce a proof for every batch, and proving is expensive: heavy GPU work, minutes per job, and costs that grow with the batch. Requirements: keep up with the chain (proofs can't fall further and further behind), meet a deadline, and control cost. Design: split a batch into many small proving jobs, run them in parallel on a pool of GPU workers fed by a job queue (Part 6), then combine the small proofs into one (recursive aggregation) for the chain to check. Handle stragglers by retrying slow jobs on another worker. Scale the pool with the backlog. Prover networks open this to outside operators who bid for jobs, so the service also needs deadlines, stakes and penalties for provers who don't deliver.

**Animate.** A batch splitting into a grid of small jobs, workers lighting up as they take them, small proofs folding together into one. A backlog meter rising when traffic spikes and the worker pool growing to match. One straggler job re-run on a second worker, and the faster copy winning. A deadline clock over each batch.

**Sim.** A proving pipeline toy with random job times and a fixed GPU pool: backlog over time at different arrival rates, with and without straggler retries. Assert the backlog stays bounded when the pool's capacity exceeds the arrival rate, and grows without limit when it doesn't.

**Links.** Parts 6 and 18. The Blockchain shorts on zero knowledge and rollup proofs. The Distributed Systems short on backpressure.

**Sources.** ZKsync docs on its prover (verify the current prover's name and design). Succinct docs on its prover network, as a named example. Dean and Barroso, "The Tail at Scale" (CACM 2013), for hedged and backup requests. ethereum.org, "Zero-knowledge rollups".

### Part 20: sd-block-builder, "How do you build the most valuable block in time?"

**Teach.** A block builder collects transactions and bundles from searchers, simulates them, packs the most valuable block it can, and bids for the slot through relays (the Blockchain short on proposer-builder separation). Requirements: hard deadlines (a slot lasts a few seconds, at the time of writing 12 on Ethereum), correctness (a bundle either runs fully and in order or not at all), and privacy (searchers' strategies must not leak). Design: ingest bundles and the public mempool, simulate each on the latest state, solve a packing problem (choose non-conflicting bundles that maximise value), keep improving the block until the deadline, and submit to several relays. The trade-off is time: every extra millisecond of searching can find more value, but a late block earns nothing.

**Animate.** A slot clock ticking down. Bundles arriving, each simulated and tagged with its value. A block filling like a suitcase, swapping a bundle out for a better one as new ones arrive. A submit line near the end of the slot: a block sent just in time wins, and one sent after the line is ignored.

**Sim.** A toy packing problem: bundles with values and conflicting accounts. Greedy by value versus an exact search on small inputs (assert greedy is never better, and measure how often it's worse). Value found over time until a deadline, showing diminishing returns.

**Links.** Parts 14 and 15. The Blockchain shorts on proposer-builder separation and on the life of a transaction. The Solidity short on who sees your transaction first.

**Sources.** Flashbots docs: bundles, `eth_sendBundle` and MEV-Boost (docs.flashbots.net). Ethereum builder-specs (github.com/ethereum/builder-specs). ethereum.org, "Proposer-builder separation".

## Design problems: exchanges, custody and staking

### Part 21: sd-withdrawals, "How does an exchange send a withdrawal safely?"

**Teach.** The reverse of a deposit, and where money actually leaves. The flow: request, then risk checks (limits, new address, account takeover signals), then a ledger hold (Part 12) so the funds can't be spent twice. Then build and sign the transaction (a later part designs the signer), broadcast it, watch it to finality, and finally settle or release the hold. **Nonce management** on account chains: one sender address sends in strict nonce order, so a stuck low-fee transaction blocks every later one. The fix is replacing it with a higher fee at the same nonce. Every step is idempotent and recorded, because a retry after a timeout must not send twice. Batch to save fees.

**Animate.** A withdrawal moving through stations: risk gate, ledger hold, signer, broadcast, confirmation counter, settled. A row of nonces 5, 6, 7 where 5 is stuck and 6 and 7 wait behind it; a replacement for 5 with a higher fee clearing the line. A timeout and retry finding the existing record instead of sending again.

**Sim.** A nonce manager under random fee spikes: stuck transactions and their replacement. Assert nonces are used once and in order, and that each withdrawal is sent at most once under random timeouts and retries.

**Links.** Parts 6 and 12. The Blockchain shorts on the life of a transaction and on exchange deposits. The Distributed Systems short on retries and idempotency.

**Sources.** ethereum.org, "Transactions" (nonce, gas, replacement). EIP-1559. Geth docs on the transaction pool (replacement rules), as a named example. Bitcoin developer guide on replace-by-fee (BIP-125), for the Bitcoin side.

### Part 22: sd-signing-service, "How do you design a wallet's signing service?"

**Teach.** The signer is the most sensitive service an exchange runs: whoever can make it sign can move the money. Keep keys out of application servers: in hardware security modules, or split with threshold signing (MPC), so no single machine holds a whole key. Put a **policy engine** in front: amount limits, address allowlists, velocity checks, and human approvals by a quorum above a threshold. Separate hot (online, small balance) from warm and cold (offline, large). Every request and approval goes to an append-only audit log. Isolate the network: the signer accepts only signed, structured requests from the withdrawal service, never raw transactions from anyone.

**Animate.** A request reaching a vault door with checks in front: policy rules lighting up, a quorum of approvers' keys turning, then the HSM signing inside the vault. A request over the limit stopped at the policy gate. Balances flowing from cold to warm to hot as the hot wallet runs low.

**Sim.** A policy engine over a stream of withdrawal requests (amounts, addresses, rates): assert that requests over the limits are held for approval and that allowlist misses are refused. A hot wallet top-up rule keeping the hot balance within a band.

**Links.** Part 21. The Blockchain shorts on key custody and HD wallets. The Identity shorts on secrets management and least privilege.

**Sources.** NIST SP 800-57 Part 1 (key management). AWS CloudHSM or Google Cloud HSM docs, as a named HSM example. RFC 9591 (FROST threshold signatures). Fireblocks or Coinbase public docs on MPC wallets and transaction policies, as named examples (what they say they offer, not their internals).

### Part 23: sd-risk-screening, "How does an exchange check whether coins are tainted?"

**Teach.** Before crediting a deposit or sending a withdrawal, an exchange checks where the coins came from and where they're going. Sanctioned addresses, stolen funds and mixers all raise risk. Requirements: an answer within the deposit or withdrawal flow (so a fast API), few false alarms, and an audit trail of every decision. Design: a label database (addresses tied to known services, sanctions lists, hacks), a graph of transactions to measure **exposure** (how much of the money passed through risky addresses, and how many hops away), a scoring service that returns allow, review or block, and a case queue for human review. Labels change, so past deposits are re-screened when a new label lands. The trade-off: more hops catch more laundering but flag more innocent users.

**Animate.** Alice's deposit arriving at a checkpoint. Its history unrolling backwards as a graph: two hops back, one branch touching a labelled hack address. An exposure meter filling with the share that passed through it. The decision gate: allow, review or block. A new label arriving next week and an old deposit lighting up for review.

**Sim.** A toy transaction graph with labelled risky addresses: exposure scores by hop limit, and how flags and false alarms change with the limit. Re-screening: assert a newly labelled address flags every past deposit within its hop range.

**Links.** Parts 16 and 21. The Blockchain shorts on UTXOs and accounts and on bridge hacks.

**Sources.** US Treasury OFAC, FAQs on sanctions and digital currency addresses (ofac.treasury.gov). FATF guidance on virtual assets and the travel rule (fatf-gafi.org). Chainalysis or TRM Labs public docs on screening APIs, as named examples of what a provider offers.

### Part 24: sd-proof-of-reserves, "How does an exchange prove it holds your money?"

**Teach.** After exchange failures, customers want proof that an exchange holds at least what it owes them. Two halves. **Liabilities**: put every customer balance in a **Merkle sum tree**, where each node holds a hash and the sum of the balances below it. The root shows the total owed, and each customer gets a short proof that their balance is included, without seeing anyone else's (the Blockchain short on Merkle trees). **Assets**: show on-chain balances of addresses the exchange controls, proven by signing a message with those keys. The proof holds if assets ≥ liabilities. The limits: it is a snapshot, it can't show hidden debts, and it needs an auditor or zero-knowledge proofs to rule out negative balances and fake accounts.

**Animate.** Customer balances as leaves, sums and hashes climbing to a root that shows the total owed. Alice checking her proof: her leaf, the sibling nodes, the root. Wallets on the asset side signing a message to prove control, and a scale comparing assets to liabilities. A sneaky negative balance hidden in a leaf, lowering the total, and a range check catching it.

**Sim.** A Merkle sum tree over toy balances: build, prove and verify one customer's inclusion. Assert the root sum equals the total, and that a hidden negative leaf is caught by a non-negative check at each node.

**Links.** Parts 12 and 22. The Blockchain shorts on Merkle trees and zero knowledge.

**Sources.** Vitalik Buterin, "Having a safe CEX: proof of solvency and beyond" (vitalik.eth.limo, 2022). Kraken's proof of reserves page and its explanation of the Merkle tree method. A second exchange's proof of reserves docs, as a named example (verify what each one actually publishes).

### Part 25: sd-validator-fleet, "How do you run thousands of validators without getting slashed?"

**Teach.** A staking company runs validators for customers, and two failures cost money in opposite directions. Being offline misses duties and loses a little reward. Signing twice gets a validator slashed, and many slashed together lose far more (the Blockchain short on staking risks). So never trade safety for uptime: a missed hour costs much less than one double signature. The design: execution and consensus clients on each machine. Validator keys kept in a **remote signer** with a slashing protection database, not on the client machines (the fencing idea from the Distributed Systems short on leases). Failover that is slow and fenced, with doppelganger checks. Client diversity across the fleet, so one client bug can't slash everyone at once. Monitoring of missed duties and of the fleet's share of any one client, data centre or cloud.

**Animate.** A fleet map of machines across three data centres, each running a pair of clients. Keys inside a separate signer vault, every request checked against a signing record. A machine failing and a standby waiting, watching the network for the key, before it takes over. A pie of client software across the fleet, and a bug in one slice greying out only that slice. A scale weighing an hour offline against one double signature.

**Sim.** A fleet of validators under random machine failures: compare fast unfenced failover with slow fenced failover, as rewards missed versus slashings (assert zero slashings when fenced). Correlation exposure: the penalty if one client's bug hits 10%, 30% or 60% of the fleet, using the spec's correlation rule (verify the constants from the spec).

**Links.** Part 9. The Blockchain shorts on proof of stake and staking risks. The Distributed Systems short on leases and fencing.

**Sources.** ethereum.org, staking and "Rewards and penalties". Ethereum consensus specs (slashing and the correlation penalty, current fork). EIP-3076 (slashing protection interchange). Web3Signer docs (remote signing and slashing protection). Lighthouse book, "Doppelganger Protection". clientdiversity.org.

## Design problems: payments, tokens and bridges

### Part 26: sd-payment-flow, "What happens after you tap Pay?"

**Teach.** A card payment is a conversation between several parties: the shop, its payment processor, the card network, and Alice's bank. **Authorize** (the bank holds the funds), then **capture** (take them), and later **settle** (money actually moves between banks). Model each payment as a **state machine** with clear states and allowed moves, so a retry or a late callback can't push it backwards. Idempotency keys on every call (Part 8). The bank's answer may come later by webhook, so the system is asynchronous. Daily reconciliation against processor reports catches what fell through. A stablecoin payment replaces some of these steps with a chain transfer, and its own finality.

**Animate.** Alice tapping Pay; a request hopping from shop to processor to network to bank and back with "approved". The payment's state machine: created, authorized, captured, settled, with refunded as a side branch. A late duplicate webhook trying to move "captured" back to "authorized" and being refused.

**Sim.** A payment state machine with random retries, duplicate and out-of-order webhooks: assert no illegal transitions and exactly one capture per payment. A reconciliation toy finding a missing capture.

**Links.** Parts 8 and 12. The Blockchain short on stablecoins. The Distributed Systems short on delivery semantics.

**Sources.** Stripe docs: "How PaymentIntents work", "Place a hold on a payment method" (authorize and capture), "Webhooks". Federal Reserve or Visa public explainer on card authorization, clearing and settlement, as the industry source.

### Part 27: sd-token-issuer, "How does a token issuer mint and redeem?"

**Teach.** A stablecoin or tokenized fund is a promise backed by assets held off the chain, so the system around the token matters more than the token. Mint: a verified customer (identity and compliance checks) sends dollars by bank wire, the issuer confirms the money arrived, records it in its ledger (Part 12), and mints tokens to the customer's allowlisted address. Redeem: the customer sends tokens back, the issuer burns them and wires dollars out, often through a queue with limits. Controls: roles for minting and pausing held in a signing service (Part 22), freezing sanctioned addresses, and daily reconciliation of tokens outstanding on every chain against reserves. Across chains, burn on one chain and mint on the other, keeping one issuer-controlled supply rather than wrapped copies.

**Animate.** Money in: a bank wire arriving, a ledger entry, and tokens appearing in Alice's wallet. Money out: tokens burning and a wire leaving. A reserve tank beside a total-supply counter that adds up every chain, and the two staying equal. An address on a sanctions list frozen. A burn on chain A and a matching mint on chain B, supply unchanged.

**Sim.** Mint, redeem and transfer events across three chains plus the reserve ledger: assert total supply on all chains equals reserves after every step, and that a mint without a matching confirmed deposit is refused. A redemption queue under a rush, with a daily limit.

**Links.** Parts 12, 22 and 26. The Blockchain shorts on stablecoins and bridges.

**Sources.** Circle docs on minting and redeeming USDC, and on its Cross-Chain Transfer Protocol (developers.circle.com). Ondo Finance docs on USDY (eligibility, minting and redemption). Paxos docs, as a third named issuer. Each named for what it publicly says it does.

### Part 28: sd-cross-chain-relayer, "How do you deliver a message from one chain to another?"

**Teach.** A relayer watches a source chain for messages (a token lock, a contract call) and delivers them to a destination chain, where a contract checks them before acting. Requirements: deliver every message exactly once, in order where order matters, only after the source block is final, and never deliver a fake one. The design: a watcher that waits for finality on the source (not just one confirmation). A proof the destination can check: signatures from a committee, a light client of the source chain, or a rollup's own bridge (the Blockchain short on bridges). Replay protection with a unique message id and nonce that the destination records. Retries with backoff, and gas funded on the destination. Rate limits on value moved per hour, plus a pause switch, because the worst case is a forged message minting unbacked tokens (the Blockchain short on bridge hacks).

**Animate.** A message leaving chain A, a finality counter filling, a relayer carrying it with a proof stamp, and chain B's contract checking the stamp and its list of used ids. A replayed message rejected because its id is already used. A relayer that delivers before finality, a reorg on chain A, and an unbacked mint on chain B. A rate-limit bucket on chain B stopping a large forged transfer partway.

**Sim.** A source chain with random reorgs and a relayer delivering after k confirmations versus after finality: count messages delivered whose source was reorged away (assert zero after finality). Replay attempts against a destination with and without a used-id set. A rate limiter capping the loss from one forged message.

**Links.** Parts 6, 7, 22 and 27. The Blockchain shorts on bridges, bridge hacks and finality. The Distributed Systems shorts on delivery semantics and distributed transactions.

**Sources.** Chainlink CCIP docs: architecture, rate limits and risk management (docs.chain.link/ccip). Wormhole docs on guardians and verified action approvals (wormhole.com/docs). IBC specification and the Hermes relayer docs (ibc.cosmos.network, hermes.informal.systems). Each is named as an example of what the product says it does, not its internals.

## Design problems: markets and lending

### Part 29: sd-price-feed, "How do you build a live price feed?"

**Teach.** A price feed gathers trades and quotes from many exchanges and publishes one trustworthy price per asset, fast. Ingest each source's stream separately, since one slow or broken source must not stall the rest. Normalise symbols and units. Aggregate with a method robust to outliers: a median, or a volume-weighted price with outlier filtering, not a plain average. Detect **staleness**: a source that stops updating must drop out, and the feed must say when it is old. Publish with pub/sub fan-out to many clients. Publish on change past a threshold, plus a heartbeat (the pattern Chainlink's on-chain feeds use).

**Animate.** Five exchange streams flowing into an aggregator. One source spiking to a crazy price: the average jumps, the median barely moves. A source going quiet, its stream greying out and dropping out after a timeout. Fan-out to many client dots. A deviation threshold line triggering a publish.

**Sim.** Five sources with noise, one spiking and one going stale: aggregate price error for mean versus median versus filtered volume-weighted price. Publish count with a deviation threshold plus heartbeat, versus publishing every tick.

**Links.** Parts 6 and 10. The Distributed Systems short on clocks (timestamps from different sources).

**Sources.** Chainlink docs, "Data Feeds" (aggregation, deviation threshold and heartbeat). Coinbase Exchange WebSocket feed docs (docs.cdp.coinbase.com), as a named source of market data. Pyth Network docs on price aggregation and confidence, as a second example.

### Part 30: sd-swap-router, "How does a swap find the best price across pools?"

**Teach.** On a decentralized exchange, a token pair can trade in many pools, and a bigger trade moves each pool's price more (price impact). A router finds the path, or split across paths, that gives the user the most tokens out. Requirements: a quote in well under a second, prices that are still true when the transaction runs, and a hard limit on how bad the result may be. Design: an indexer keeps each pool's current reserves, a search over paths (direct, through one middle token, split across pools) estimates output after fees, price impact and gas, and the quote carries a minimum amount out (slippage limit) and a deadline. The traps: a quote goes stale within a block, and a public swap with loose slippage invites sandwich attacks (the Solidity short on who sees your transaction first), so routers offer private submission.

**Animate.** Three pools for the same pair, each a seesaw of reserves. A big trade through one pool tipping it hard, then the same trade split across three tipping each a little and getting more out. A path through a middle token winning on price but losing once gas is counted. A quote's minimum-out line, and Mallory's sandwich pushing the result below it, so the swap reverts instead of losing money.

**Sim.** Constant-product pools (x × y = k, with fees) for one pair: output for a trade through each pool, through a two-hop path, and split optimally across pools (assert the split is at least as good as the best single pool). Output after gas for small versus large trades.

**Links.** Parts 16 and 29. The Solidity shorts on vaults and on who sees your transaction first.

**Sources.** Uniswap docs: v2 pool math and the v3 or v4 concepts pages (docs.uniswap.org). Adams and others, "Uniswap v2 Core" whitepaper (constant product formula). 1inch or Jupiter docs on routing and split orders, as named examples.

### Part 31: sd-liquidation-bot, "How does a lending market stay solvent when prices crash?"

**Teach.** A lending protocol lets Alice borrow against collateral, and when prices fall her loan can become unsafe. Then anyone may liquidate it: repay part of the debt and take collateral at a discount (the Blockchain short on stablecoins shows the same idea for vaults). The protocol relies on outside bots to do this fast. A liquidation bot's design: an indexer of every position, a price feed (Part 29) to recompute each position's health, a trigger when health drops below one, a simulation of the liquidation against the latest state, and fast submission, often with borrowed funds repaid in the same transaction (a flash loan) and through a private channel so others can't copy it. Requirements: speed (many bots race for the same position), correctness (a failed liquidation still costs gas), and profit after gas. For the protocol, the trade-off is set by its parameters: the discount must pay bots enough to act in a crash, but not so much that borrowers lose too much.

**Animate.** Positions as gauges of health. A price drop pulling several gauges below one. Bots racing to the same position, one transaction landing and the others failing. A flash loan arrow: borrow, repay Alice's debt, receive collateral, sell some, repay the loan, all in one transaction, with profit left over.

**Sim.** Positions with random collateral and debt under a price path: health factors over time, which positions become liquidatable, and profit after a fixed gas cost at different liquidation discounts. Assert no liquidation is triggered while health is at or above one.

**Links.** Parts 16, 20 and 29. The Blockchain short on stablecoins. The Solidity short on who sees your transaction first.

**Sources.** Aave docs on liquidations, health factor and close factor (aave.com/docs, verify the current version). Aave docs on flash loans. Compound docs on liquidation, as a second named protocol. Qin and others, "An Empirical Study of DeFi Liquidations" (IMC 2021).

### Part 32: sd-matching-engine, "How does an exchange match buyers and sellers?"

**Teach.** The order book holds buy orders (bids) and sell orders (asks), sorted by price, then by arrival time (**price-time priority**). A new order that crosses the best opposite price trades, and the rest rests on the book. The engine must be deterministic and fast, so a common design runs **one thread per market** over an in-memory book. Inputs come through a **sequencer** that gives every order a number, and outputs go to an event log. Replaying the log rebuilds the book exactly, which gives failover and audit (state machine replication). Around the engine: risk checks before orders reach it, and market data and the ledger fed from its event log.

**Animate.** A ladder of bids and asks. A buy order arriving and eating through two ask levels, partial fill resting on the book. Two orders at the same price matched by arrival order. Orders entering through a numbering gate into a single engine, events streaming out to a log, and a standby engine replaying the log to the same book.

**Sim.** A price-time matching engine over a random order stream: assert price-time priority on every fill, no crossed book after each step, and that replaying the event log rebuilds an identical book.

**Links.** The Distributed Systems shorts on logs and Raft (state machine replication). Part 12.

**Sources.** Coinbase Exchange docs on matching (price-time priority) and order types (docs.cdp.coinbase.com). Martin Fowler, "The LMAX Architecture" (martinfowler.com). Nasdaq or CME public docs on matching algorithms, as an industry example.

## Capstone

### Part 33: sd-wallet-backend, "How does a wallet app show your balance on every chain?"

**Teach.** The capstone: put the earlier parts together. A wallet app shows balances, history and alerts across several chains for millions of users. Balances come from nodes through an RPC gateway (Part 15), cached per block. History comes from an indexer (Part 16), and live updates from a stream (Part 17), because nodes can't answer "all transfers to this address" quickly. Token prices come from a price feed (Part 29). Push notifications fire when the indexer sees a transfer to a user's address, at the user's chosen confidence (pending or final). Watch for the traps: fake tokens with real names, spam airdrops, and showing a pending transfer as final. The keys stay on the phone, so the backend only ever reads.

**Animate.** A phone screen with balances on three chains. Behind it, the services from earlier parts lighting up one by one: gateway, indexer, price feed, notifier. An incoming transfer showing "pending" then "final". A spam token with a famous name filtered out by its contract address.

**Sim.** An end-to-end toy: a chain with a reorg, an indexer, a balance cache and a notifier. Assert the shown balance always matches the canonical chain at the chosen confidence, and that no notification fires for a transfer that a reorg removed.

**Links.** Parts 4, 15, 16, 17 and 29. The Blockchain shorts on exchange deposits and finality.

**Sources.** Ethereum JSON-RPC specification. ethereum.org on block tags (pending, safe, finalized). The token list standard (tokenlists.org) for known tokens. Firebase Cloud Messaging or Apple Push Notification service docs, as named push examples.
