# System Design series: plan (2026-12-22)

A new playlist, **System Design** (id `system-design`), of 22 parts. Parts 1 to 12 are the building blocks; parts 13 to 22 are design problems from the field the job tracker targets: blockchain infrastructure and payments. The large employers in the tracker (Coinbase, Robinhood, Stripe, Kraken, Jump) hire through coding rounds plus a system design round (`~/Coding/blockchain-ecosystem/docs/job-market-summary.md`, section 6). The roadmap's own checkpoint is "design an exchange's ETH deposit service on a whiteboard".

The shorts are **conceptual explainers**, not a course in any tool or cloud. Each part teaches one idea or one design, the trade-off behind it, and the classic trap, with animated diagrams doing most of the teaching. Products (Nginx, Redis, Kafka, Kubernetes) appear only as named examples of an idea. Numbers come from small Python simulations that the checker runs.

This playlist **applies** the Distributed Systems playlist (`docs/distributed-systems-shorts-plan.md`). Build that one first, so these parts can point back to it.

## Series rules

- **One idea per part, built from earlier parts.** Each part names the earlier part it builds on in one sentence and never reteaches it. Later parts are not named, except as "a later part".
- **Point back to the ideas instead of reteaching them.** Name another playlist's short by its topic, never by its part number ("the Distributed Systems short on idempotency"). The shorts this series leans on:
  - Distributed Systems: `ds-retries-idempotency`, `ds-delivery-semantics`, `ds-replication`, `ds-consistency-models`, `ds-quorums`, `ds-leases-fencing`, `ds-sharding`, `ds-transactions`, `ds-distributed-transactions`, `ds-logs`, `ds-backpressure`.
  - Blockchain: `bc-bridges` and `bc-bridge-hacks` (cross-chain messages), `bc-proof-of-stake` and `bc-staking-risks` (validators and slashing), `bc-forks` (reorgs), `bc-finality`, `bc-nodes`, `bc-transaction-life` (nonces and fees), `bc-key-custody` (hot and cold keys, multisig, threshold signatures), `bc-exchange-deposits` (counting a deposit).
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
- Tags: `[system-design, interviews]`, plus `blockchain` on parts 13 to 17 and 19 to 22, and `payments` on parts 12 and 18.
- `draft: false`.

## Final order

**Dates: to confirm.** The free week after the Blockchain playlist (12-13 to 12-19) goes to Distributed Systems. 12-20 to 12-22 are full of NeetCode shorts, and today is 12-22.

| Part | Slug | Title | Music |
|---|---|---|---|
| 1 | sd-approach | How do you answer a system design question? | zen-lullaby-gears |
| 2 | sd-estimates | How big does the system need to be? | acoustic |
| 3 | sd-load-balancing | How does a load balancer share the work? | chillhop |
| 4 | sd-caching | Where should the cache go, and when does it lie? | deep-house |
| 5 | sd-databases | How do you choose a database? | focus |
| 6 | sd-queues | Why put a queue between two services? | lofi-house |
| 7 | sd-rate-limiting | How does a rate limiter say no? | marimba |
| 8 | sd-api-design | What makes an API hard to misuse? | space-star-sequencer |
| 9 | sd-reliability | How do you keep a service up when parts fail? | zen-lullaby-gears |
| 10 | sd-observability | How do you know what your system is doing? | acoustic |
| 11 | sd-deployments | How do you ship without breaking production? | chillhop |
| 12 | sd-ledger | How should a system store money? | deep-house |
| 13 | sd-rpc-gateway | How do you serve millions of calls to blockchain nodes? | focus |
| 14 | sd-block-indexer | How do you index a chain that can rewrite itself? | lofi-house |
| 15 | sd-withdrawals | How does an exchange send a withdrawal safely? | marimba |
| 16 | sd-signing-service | How do you design a wallet's signing service? | space-star-sequencer |
| 17 | sd-validator-fleet | How do you run thousands of validators without getting slashed? | zen-lullaby-gears |
| 18 | sd-payment-flow | What happens after you tap Pay? | acoustic |
| 19 | sd-price-feed | How do you build a live price feed? | chillhop |
| 20 | sd-cross-chain-relayer | How do you deliver a message from one chain to another? | deep-house |
| 21 | sd-matching-engine | How does an exchange match buyers and sellers? | focus |
| 22 | sd-wallet-backend | How does a wallet app show your balance on every chain? | lofi-house |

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

**Teach.** A rate limiter protects a service from overload and abuse by capping each client. The **token bucket**: tokens drip in at a steady rate up to a burst size, and each request spends one or is refused. A fixed window is simple but lets a double burst through at the boundary. A sliding window smooths that. Across many servers, the count lives in a shared store, or each server gets a share of the limit. Say no clearly: HTTP 429 with a Retry-After header. Limit by API key, by user, and by IP, because each stops a different abuse.

**Animate.** A bucket filling with tokens at a steady drip; requests taking tokens; a burst emptying the bucket and the next requests bouncing with 429. A fixed window letting two bursts through either side of a boundary, and the sliding window catching it.

**Sim.** A token bucket with rate r and burst b over a bursty request stream: accepted count matches the bucket formula. The fixed-window boundary burst: assert up to 2× the limit gets through in a short span, and that the sliding window caps it.

**Links.** Part 3. The Distributed Systems short on backpressure.

**Sources.** Stripe blog, "Scaling your API with rate limiters". RFC 6585 (HTTP status 429). Envoy docs, global and local rate limiting, as a named example. Google Cloud Architecture Center, "Rate-limiting strategies and techniques".

### Part 8: sd-api-design, "What makes an API hard to misuse?"

**Teach.** An API is a promise other engineers build on, so design it to be hard to misuse. Make unsafe operations retry-safe with **idempotency keys** (from the Distributed Systems short on idempotency). Paginate with **cursors**, not page numbers, so new rows don't shift results. Return clear errors and say which ones are worth retrying. Version the API so old clients keep working. **Webhooks** for events: sign each one so receivers can check it really came from you, retry with backoff, and expect receivers to dedupe. Long jobs return a status to poll instead of hanging the request.

**Animate.** Page-number pagination skipping a row when a new one arrives; a cursor carrying on cleanly. A webhook travelling to a receiver with a signature stamp; a forged one without a valid stamp being rejected; a failed delivery retried later and deduped.

**Sim.** Page-number versus cursor pagination over a list with inserts between pages: count skipped and repeated rows (assert zero with cursors). Webhook signature check with HMAC-SHA256: valid passes, a one-byte change fails.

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

## Design problems

### Part 13: sd-rpc-gateway, "How do you serve millions of calls to blockchain nodes?"

**Teach.** Apps talk to chains through JSON-RPC calls to nodes, and node providers sit in front of many nodes. Requirements: high request volume, low latency, correct answers, and many customers with their own limits. A pool of nodes behind a gateway. Route by method: archive-only calls (old state) go to archive nodes, sending a transaction goes to well-connected nodes. Health means more than "up": a node that is several blocks behind the head serves stale answers, so track block lag. Cache by block: an answer for a finalized block never changes, while "latest" changes every block. Per-key rate limits (Part 7) and fan-out of new-block subscriptions over WebSockets.

**Animate.** Requests entering a gateway and fanning out to nodes. One node's block height falling behind and the gateway routing around it. A call for an old block going to the archive node. A cached response for a finalized block served instantly, while a "latest" call misses.

**Sim.** Nodes with random lag: share of stale answers with plain round robin versus lag-aware routing (assert near zero with a lag limit). Cache hit rate for a toy request mix by block tag.

**Links.** Parts 3, 4 and 7. The Blockchain shorts on nodes and finality. The Go short on talking to a node.

**Sources.** Ethereum JSON-RPC specification (ethereum.github.io/execution-apis). ethereum.org, "Nodes and clients" (full versus archive nodes). ethereum.org on block tags (latest, safe, finalized). One node provider's public docs on rate limits or archive access (Alchemy, QuickNode or Helius), as a named example.

### Part 14: sd-block-indexer, "How do you index a chain that can rewrite itself?"

**Teach.** An indexer turns blocks into queryable tables (transfers by address, events by contract). Two modes: **backfill** history in parallel ranges, and **follow the head** one block at a time. The hard part is reorgs: store each block's hash and parent hash. When a new block's parent doesn't match, walk back to the common ancestor, undo the rows from the orphaned blocks, and apply the new ones. Writes keyed by block hash make replays idempotent. Downstream readers choose: fast data from the head that may change, or final data behind a finality watermark. Publish changes on a log so other services can follow.

**Animate.** A conveyor of blocks feeding tables. A fork: block 101's parent hash not matching, the indexer stepping back to 100, rows for the old 101 struck out, and the new 101 and 102 applied. A watermark line marking where data becomes final. Backfill workers filling ranges in parallel behind the head follower.

**Sim.** A toy chain with random reorgs up to depth 3: the indexer's tables after each step must equal a fresh rebuild from the current canonical chain (assert at every step).

**Links.** The Blockchain shorts on forks and finality. The Go shorts on reorg-safe code and on fetching a million blocks. The Distributed Systems short on logs.

**Sources.** ethereum.org, "Blocks" and finality block tags. The Graph docs on how indexing handles chain reorganisations (thegraph.com/docs). Bitcoin developer guide on block chain reorganisation (developer.bitcoin.org).

### Part 15: sd-withdrawals, "How does an exchange send a withdrawal safely?"

**Teach.** The reverse of a deposit, and where money actually leaves. The flow: request, then risk checks (limits, new address, account takeover signals), then a ledger hold (Part 12) so the funds can't be spent twice. Then build and sign the transaction (Part 16), broadcast it, watch it to finality, and finally settle or release the hold. **Nonce management** on account chains: one sender address sends in strict nonce order, so a stuck low-fee transaction blocks every later one. The fix is replacing it with a higher fee at the same nonce. Every step is idempotent and recorded, because a retry after a timeout must not send twice. Batch to save fees.

**Animate.** A withdrawal moving through stations: risk gate, ledger hold, signer, broadcast, confirmation counter, settled. A row of nonces 5, 6, 7 where 5 is stuck and 6 and 7 wait behind it; a replacement for 5 with a higher fee clearing the line. A timeout and retry finding the existing record instead of sending again.

**Sim.** A nonce manager under random fee spikes: stuck transactions and their replacement. Assert nonces are used once and in order, and that each withdrawal is sent at most once under random timeouts and retries.

**Links.** Parts 6 and 12. The Blockchain shorts on the life of a transaction and on exchange deposits. The Distributed Systems short on retries and idempotency.

**Sources.** ethereum.org, "Transactions" (nonce, gas, replacement). EIP-1559. Geth docs on the transaction pool (replacement rules), as a named example. Bitcoin developer guide on replace-by-fee (BIP-125), for the Bitcoin side.

### Part 16: sd-signing-service, "How do you design a wallet's signing service?"

**Teach.** The signer is the most sensitive service an exchange runs: whoever can make it sign can move the money. Keep keys out of application servers: in hardware security modules, or split with threshold signing (MPC), so no single machine holds a whole key. Put a **policy engine** in front: amount limits, address allowlists, velocity checks, and human approvals by a quorum above a threshold. Separate hot (online, small balance) from warm and cold (offline, large). Every request and approval goes to an append-only audit log. Isolate the network: the signer accepts only signed, structured requests from the withdrawal service, never raw transactions from anyone.

**Animate.** A request reaching a vault door with checks in front: policy rules lighting up, a quorum of approvers' keys turning, then the HSM signing inside the vault. A request over the limit stopped at the policy gate. Balances flowing from cold to warm to hot as the hot wallet runs low.

**Sim.** A policy engine over a stream of withdrawal requests (amounts, addresses, rates): assert that requests over the limits are held for approval and that allowlist misses are refused. A hot wallet top-up rule keeping the hot balance within a band.

**Links.** Part 15. The Blockchain shorts on key custody and HD wallets. The Identity shorts on secrets management and least privilege.

**Sources.** NIST SP 800-57 Part 1 (key management). AWS CloudHSM or Google Cloud HSM docs, as a named HSM example. RFC 9591 (FROST threshold signatures). Fireblocks or Coinbase public docs on MPC wallets and transaction policies, as named examples (what they say they offer, not their internals).

### Part 17: sd-validator-fleet, "How do you run thousands of validators without getting slashed?"

**Teach.** A staking company runs validators for customers, and two failures cost money in opposite directions. Being offline misses duties and loses a little reward. Signing twice gets a validator slashed, and many slashed together lose far more (the Blockchain short on staking risks). So never trade safety for uptime: a missed hour costs much less than one double signature. The design: execution and consensus clients on each machine. Validator keys kept in a **remote signer** with a slashing protection database, not on the client machines (the fencing idea from the Distributed Systems short on leases). Failover that is slow and fenced, with doppelganger checks. Client diversity across the fleet, so one client bug can't slash everyone at once. Monitoring of missed duties and of the fleet's share of any one client, data centre or cloud.

**Animate.** A fleet map of machines across three data centres, each running a pair of clients. Keys inside a separate signer vault, every request checked against a signing record. A machine failing and a standby waiting, watching the network for the key, before it takes over. A pie of client software across the fleet, and a bug in one slice greying out only that slice. A scale weighing an hour offline against one double signature.

**Sim.** A fleet of validators under random machine failures: compare fast unfenced failover with slow fenced failover, as rewards missed versus slashings (assert zero slashings when fenced). Correlation exposure: the penalty if one client's bug hits 10%, 30% or 60% of the fleet, using the spec's correlation rule (verify the constants from the spec).

**Links.** Part 9. The Blockchain shorts on proof of stake and staking risks. The Distributed Systems short on leases and fencing.

**Sources.** ethereum.org, staking and "Rewards and penalties". Ethereum consensus specs (slashing and the correlation penalty, current fork). EIP-3076 (slashing protection interchange). Web3Signer docs (remote signing and slashing protection). Lighthouse book, "Doppelganger Protection". clientdiversity.org.

### Part 18: sd-payment-flow, "What happens after you tap Pay?"

**Teach.** A card payment is a conversation between several parties: the shop, its payment processor, the card network, and Alice's bank. **Authorize** (the bank holds the funds), then **capture** (take them), and later **settle** (money actually moves between banks). Model each payment as a **state machine** with clear states and allowed moves, so a retry or a late callback can't push it backwards. Idempotency keys on every call (Part 8). The bank's answer may come later by webhook, so the system is asynchronous. Daily reconciliation against processor reports catches what fell through. A stablecoin payment replaces some of these steps with a chain transfer, and its own finality.

**Animate.** Alice tapping Pay; a request hopping from shop to processor to network to bank and back with "approved". The payment's state machine: created, authorized, captured, settled, with refunded as a side branch. A late duplicate webhook trying to move "captured" back to "authorized" and being refused.

**Sim.** A payment state machine with random retries, duplicate and out-of-order webhooks: assert no illegal transitions and exactly one capture per payment. A reconciliation toy finding a missing capture.

**Links.** Parts 8 and 12. The Blockchain short on stablecoins. The Distributed Systems short on delivery semantics.

**Sources.** Stripe docs: "How PaymentIntents work", "Place a hold on a payment method" (authorize and capture), "Webhooks". Federal Reserve or Visa public explainer on card authorization, clearing and settlement, as the industry source.

### Part 19: sd-price-feed, "How do you build a live price feed?"

**Teach.** A price feed gathers trades and quotes from many exchanges and publishes one trustworthy price per asset, fast. Ingest each source's stream separately, since one slow or broken source must not stall the rest. Normalise symbols and units. Aggregate with a method robust to outliers: a median, or a volume-weighted price with outlier filtering, not a plain average. Detect **staleness**: a source that stops updating must drop out, and the feed must say when it is old. Publish with pub/sub fan-out to many clients. Publish on change past a threshold, plus a heartbeat (the pattern Chainlink's on-chain feeds use).

**Animate.** Five exchange streams flowing into an aggregator. One source spiking to a crazy price: the average jumps, the median barely moves. A source going quiet, its stream greying out and dropping out after a timeout. Fan-out to many client dots. A deviation threshold line triggering a publish.

**Sim.** Five sources with noise, one spiking and one going stale: aggregate price error for mean versus median versus filtered volume-weighted price. Publish count with a deviation threshold plus heartbeat, versus publishing every tick.

**Links.** Parts 6 and 10. The Distributed Systems short on clocks (timestamps from different sources).

**Sources.** Chainlink docs, "Data Feeds" (aggregation, deviation threshold and heartbeat). Coinbase Exchange WebSocket feed docs (docs.cdp.coinbase.com), as a named source of market data. Pyth Network docs on price aggregation and confidence, as a second example.

### Part 20: sd-cross-chain-relayer, "How do you deliver a message from one chain to another?"

**Teach.** A relayer watches a source chain for messages (a token lock, a contract call) and delivers them to a destination chain, where a contract checks them before acting. Requirements: deliver every message exactly once, in order where order matters, only after the source block is final, and never deliver a fake one. The design: a watcher that waits for finality on the source (not just one confirmation). A proof the destination can check: signatures from a committee, a light client of the source chain, or a rollup's own bridge (the Blockchain short on bridges). Replay protection with a unique message id and nonce that the destination records. Retries with backoff, and gas funded on the destination. Rate limits on value moved per hour, plus a pause switch, because the worst case is a forged message minting unbacked tokens (the Blockchain short on bridge hacks).

**Animate.** A message leaving chain A, a finality counter filling, a relayer carrying it with a proof stamp, and chain B's contract checking the stamp and its list of used ids. A replayed message rejected because its id is already used. A relayer that delivers before finality, a reorg on chain A, and an unbacked mint on chain B. A rate-limit bucket on chain B stopping a large forged transfer partway.

**Sim.** A source chain with random reorgs and a relayer delivering after k confirmations versus after finality: count messages delivered whose source was reorged away (assert zero after finality). Replay attempts against a destination with and without a used-id set. A rate limiter capping the loss from one forged message.

**Links.** Parts 6, 7 and 16. The Blockchain shorts on bridges, bridge hacks and finality. The Distributed Systems shorts on delivery semantics and distributed transactions.

**Sources.** Chainlink CCIP docs: architecture, rate limits and risk management (docs.chain.link/ccip). Wormhole docs on guardians and verified action approvals (wormhole.com/docs). IBC specification and the Hermes relayer docs (ibc.cosmos.network, hermes.informal.systems). Each is named as an example of what the product says it does, not its internals.

### Part 21: sd-matching-engine, "How does an exchange match buyers and sellers?"

**Teach.** The order book holds buy orders (bids) and sell orders (asks), sorted by price, then by arrival time (**price-time priority**). A new order that crosses the best opposite price trades, and the rest rests on the book. The engine must be deterministic and fast, so a common design runs **one thread per market** over an in-memory book. Inputs come through a **sequencer** that gives every order a number, and outputs go to an event log. Replaying the log rebuilds the book exactly, which gives failover and audit (state machine replication). Around the engine: risk checks before orders reach it, and market data and the ledger fed from its event log.

**Animate.** A ladder of bids and asks. A buy order arriving and eating through two ask levels, partial fill resting on the book. Two orders at the same price matched by arrival order. Orders entering through a numbering gate into a single engine, events streaming out to a log, and a standby engine replaying the log to the same book.

**Sim.** A price-time matching engine over a random order stream: assert price-time priority on every fill, no crossed book after each step, and that replaying the event log rebuilds an identical book.

**Links.** The Distributed Systems shorts on logs and Raft (state machine replication). Part 12.

**Sources.** Coinbase Exchange docs on matching (price-time priority) and order types (docs.cdp.coinbase.com). Martin Fowler, "The LMAX Architecture" (martinfowler.com). Nasdaq or CME public docs on matching algorithms, as an industry example.

### Part 22: sd-wallet-backend, "How does a wallet app show your balance on every chain?"

**Teach.** The capstone: put the earlier parts together. A wallet app shows balances, history and alerts across several chains for millions of users. Balances come from nodes through an RPC gateway (Part 13), cached per block. History comes from an indexer (Part 14), because nodes can't answer "all transfers to this address" quickly. Token prices come from a price feed (Part 19). Push notifications fire when the indexer sees a transfer to a user's address, at the user's chosen confidence (pending or final). Watch for the traps: fake tokens with real names, spam airdrops, and showing a pending transfer as final. The keys stay on the phone, so the backend only ever reads.

**Animate.** A phone screen with balances on three chains. Behind it, the services from earlier parts lighting up one by one: gateway, indexer, price feed, notifier. An incoming transfer showing "pending" then "final". A spam token with a famous name filtered out by its contract address.

**Sim.** An end-to-end toy: a chain with a reorg, an indexer, a balance cache and a notifier. Assert the shown balance always matches the canonical chain at the chosen confidence, and that no notification fires for a transfer that a reorg removed.

**Links.** Parts 4, 13, 14 and 19. The Blockchain shorts on exchange deposits and finality.

**Sources.** Ethereum JSON-RPC specification. ethereum.org on block tags (pending, safe, finalized). The token list standard (tokenlists.org) for known tokens. Firebase Cloud Messaging or Apple Push Notification service docs, as named push examples.
