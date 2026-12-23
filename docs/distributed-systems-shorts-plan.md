# Distributed Systems series: plan (2026-12-22)

A new playlist, **Distributed Systems** (id `distributed-systems`), of 18 parts from beginner to advanced. It covers the ideas behind the infrastructure roles in the job tracker (`~/Coding/blockchain-ecosystem/docs/job-market-summary.md`). Distributed systems is the most-requested skill after the languages, named in 25 of the 123 realistic roles, and it sits under the Kafka and Postgres asks too. The roles are nodes, indexers, wallets and payment rails at Coinbase, Robinhood, Stripe and Tempo, Helius, Chainlink, Matter Labs and Anza.

The shorts are **conceptual explainers**, not a course in any tool. Each part teaches one idea, why it matters, and the classic trap, with animation doing most of the teaching. Kafka, Postgres, etcd and similar tools appear only as named examples of an idea, never as a walkthrough. Numbers come from small Python simulations that the checker runs.

**Every part is taught through blockchain infrastructure.** A blockchain is a replicated log kept by many nodes, and the services around it (RPC gateways, indexers, exchange ledgers, signers, validators) are classic distributed systems. Each part states the general idea first, in a card or two, then uses a blockchain case as its main worked example. This makes the playlist useful for blockchain interviews, not a generic course.

This playlist teaches the ideas. The **System Design** playlist (`docs/system-design-shorts-plan.md`) puts them to work. It was built first and is published, so link to it. Where a part here shows an idea that a System Design part already used, point to that short by its topic ("the System Design short on withdrawals").

## Series rules

- **One idea per part, built from earlier parts.** Each part names the earlier part it builds on in one sentence ("Part three showed why a retry can run twice"), and never reteaches it. Later parts are not named, except as "a later part".
- **General idea first, blockchain case second.** Open with the idea in plain terms (one or two cards, a generic picture), then switch to the blockchain worked example named in the entry below, which carries the walk and the simulation. The recap states the general idea, so it holds outside blockchain too.
- **Cross-playlist pointers.** Point to a short in another playlist in one sentence and a source link; do not reteach it. **Name another playlist's short by its topic, never by its part number** ("the Blockchain short on BFT quorums"), because inserts renumber playlists. The shorts this series leans on:
  - `bc-consensus` (How do strangers agree without a boss?): safety, liveness, FLP.
  - `bc-forks` (What happens when two blocks arrive at once?): reorgs.
  - `bc-nodes` (What does a node actually do?): gossip, full and archive nodes.
  - `bc-transaction-life` (What happens between send and final?): nonces, mempool, fees.
  - `bc-finality` (What does final really mean?): probabilistic and economic finality.
  - `bc-bft-quorums` and `bc-bft-voting`: quorums and voting when nodes can lie.
  - `bc-gasper` (How does Ethereum's consensus work?): fork choice plus finality.
  - `bc-staking-risks` (What can go wrong with staking?): slashing for double signing.
  - `bc-sequencers` (Who orders a rollup's transactions?): sequencers.
  - `bc-solana` (How does Solana run transactions in parallel?): account locks.
  - `bc-bridges` (How do bridges move tokens between chains?): cross-chain transfers.
  - `bc-exchange-deposits` (How should an exchange count a deposit?): crediting deposits.
  - `go-context-select`, `go-worker-pool`, `go-postgres`, `go-reorg-safe`, `go-json-rpc`: the same ideas in Go code.
  Links use `https://imranpollob.com/shorts/<slug>/`.
- **Crash faults here, lying nodes in Blockchain.** Every part assumes machines may crash, pause or lose messages, but do not lie. Say so where it matters (Raft, quorums), and point to the Blockchain BFT shorts for nodes that lie.
- **Shared cast.** Users are Alice and Bob. Servers are S1, S2, S3, and so on. Blockchain nodes are N1, N2, N3, and so on. Validators are V1, V2, as in the Blockchain series. A network fault is shown as a cut cable or a pause, never as a person. Mallory appears only where a part's example involves an attacker.
- **Shared vocabulary.** Use these words the same way everywhere: node, replica, leader, follower, request, response, timeout, retry, idempotent, partition (network), shard (data), quorum, log, offset, commit, linearizable, eventually consistent, lease, term. Blockchain words keep the Blockchain series' meaning: block, block height, reorg, confirmation, finality, nonce, mempool.
- **Two meanings of partition.** A network partition is a cut between nodes. Data partitioning is called **sharding** in this series, to keep the two apart.
- **Claims about real systems need a fetched source.** For example, how Kafka orders messages, what Postgres's isolation levels allow, how Spanner's TrueTime works, Bitcoin's timestamp rules, Ethereum's slot timing, or how a client's slashing protection works. Use the system's own documentation, specification or the original paper. Version-dependent facts (Kafka's delivery settings, Postgres's default isolation level, Ethereum's slot length, mempool size limits) need "at the time of writing" or no number.
- **Interview focus without an interview line.** The quiz asks the questions an interviewer would ask. The recap has no "in an interview, say" line.
- Tags: `[distributed-systems, interviews, blockchain]`.
- `draft: false`.

## Final order and dates

**Dates:** three a day after the System Design playlist, which ends 2026-12-23: 2026-12-24 to 12-29 at 06:00, 12:00 and 18:00 UTC.

| Part | Slug | Title | Blockchain worked example | Date (UTC) | Music |
|---|---|---|---|---|---|
| 1 | ds-why-distributed | Why split a system across machines? | An exchange's deposit service, one server versus three; a chain as the extreme case | 12-24 06:00 | acoustic |
| 2 | ds-partial-failure | Why is a timeout not an answer? | A transaction broadcast that times out | 12-24 12:00 | chillhop |
| 3 | ds-retries-idempotency | Why can a retry charge you twice? | A withdrawal resent with a new nonce | 12-24 18:00 | deep-house |
| 4 | ds-delivery-semantics | Is exactly-once delivery possible? | Crediting each deposit exactly once | 12-25 06:00 | focus |
| 5 | ds-clocks | Why can't servers trust their clocks? | Block timestamps, and ordering by block not by time | 12-25 12:00 | lofi-house |
| 6 | ds-logical-clocks | How do you order events without a clock? | Block height as a shared clock; mempools with no order | 12-25 18:00 | marimba |
| 7 | ds-replication | How does a database keep its copies in sync? | Nodes behind the head; an exchange ledger's replicas | 12-26 06:00 | space-star-sequencer |
| 8 | ds-consistency-models | What does consistent actually mean? | Load-balanced RPC nodes and block numbers going backwards | 12-26 12:00 | zen-lullaby-gears |
| 9 | ds-cap | What does the CAP theorem really say? | Longest-chain chains fork, BFT chains halt, Ethereum does both | 12-26 18:00 | acoustic |
| 10 | ds-quorums | How do quorums keep copies honest? | Asking several RPC nodes and taking the majority | 12-27 06:00 | chillhop |
| 11 | ds-failure-detection | How do thousands of nodes know who is alive? | Gossip in a peer-to-peer network | 12-27 12:00 | deep-house |
| 12 | ds-leases-fencing | Why can two servers both think they lead? | A backup validator that double signs | 12-27 18:00 | focus |
| 13 | ds-raft | How does Raft agree on one log? | Keeping one active rollup sequencer; Raft versus Tendermint | 12-28 06:00 | lofi-house |
| 14 | ds-sharding | How do you split data across machines? | An indexer's transfers table, and hot addresses | 12-28 12:00 | marimba |
| 15 | ds-transactions | What does a transaction really promise? | Two withdrawals racing past one balance check | 12-28 18:00 | space-star-sequencer |
| 16 | ds-distributed-transactions | How do you commit across two databases? | A ledger and a chain that can't share a commit | 12-29 06:00 | zen-lullaby-gears |
| 17 | ds-logs | Why do so many systems run on a log? | The chain as a log; an indexer as its consumer | 12-29 12:00 | acoustic |
| 18 | ds-backpressure | What happens when work arrives faster than you can do it? | The mempool and fees as backpressure | 12-29 18:00 | chillhop |

The date field is `2026-12-DDTHH:00:00Z`.

---

## Foundations

### Part 1: ds-why-distributed, "Why split a system across machines?"

**Teach.** One machine is simple: one clock, one memory, and it either works or it doesn't. Three reasons to use many: more load than one machine can take, staying up when a machine dies, and being near users far apart. The price is **partial failure**: some parts work while others don't, and you can't always tell which. The fallacies of distributed computing (the network is reliable, latency is zero, bandwidth is infinite, and so on). When one big machine plus a backup is the right answer.

**Blockchain case.** An exchange's deposit service on one server goes down during a market rush and deposits stop being credited. Three servers behind a load balancer keep going when one dies, but now they must agree on who credits what. A blockchain is the extreme case: thousands of machines, no owner, and every fallacy in play.

**Animate.** One server under rising load, its queue overflowing. Three copies sharing the load, one going dark while the others carry on. Zoom out to a world map of chain nodes, messages crossing oceans at different speeds. The fallacies as a checklist, each struck through by a short failure.

**Sim.** A toy capacity model: deposits per second against one server versus three (with one failed), showing headroom. A latency table for same-rack versus cross-continent round trips, labelled as illustrative or taken from a cited source.

**Links.** The Blockchain short on why blockchains exist. System Design shorts that use this idea (link by topic): approach, reliability.

**Sources.** Peter Deutsch and others, "Fallacies of Distributed Computing" (as summarised by Arnon Rotem-Gal-Oz's paper, or a reputable copy). AWS Builders' Library, "Challenges with distributed systems". ethereum.org, "Nodes and clients" (for the network of nodes).

### Part 2: ds-partial-failure, "Why is a timeout not an answer?"

**Teach.** A request with no reply has four possible stories: lost on the way, the server is slow, the server crashed before acting, or it acted and the reply was lost. From the sender's side they all look the same. A timeout is a guess, not a fact: too short and you give up on healthy servers, too long and users wait. The two generals problem: no number of messages over a lossy link makes both sides certain. What you do instead: design so that not knowing is safe (Part 3), and find out the truth some other way.

**Blockchain case.** Alice's wallet sends a signed transaction to an RPC node, and the call times out. The four stories: the node never got it, the node is slow, the node got it and is gossiping it, or it's already in a block and only the reply was lost. Guessing is dangerous. The safe move is to ask the chain: look the transaction up by its hash, or check the sender's nonce.

**Animate.** Four copies of the same broadcast, each failing at a different point, all ending in the same spinner on Alice's screen. A timeout dial sliding between "gives up on healthy nodes" and "users wait forever". Two generals sending messengers back and forth. Alice's wallet asking a second node "is this hash in a block?" and getting a clear answer.

**Sim.** A toy RPC with random delay and loss. Measure how often a fixed timeout wrongly declares a healthy node dead, at three timeout values. Show that looking up by hash afterwards finds the true outcome in every case.

**Links.** The Blockchain shorts on consensus (partial synchrony) and on the life of a transaction. The Go short on stopping code on time. System Design shorts that use this idea (link by topic): withdrawals (a timeout is not a no), reliability.

**Sources.** AWS Builders' Library, "Timeouts, retries, and backoff with jitter". Jim Gray's description of the two generals problem ("Notes on Data Base Operating Systems", 1978) or a reputable summary. Ethereum JSON-RPC specification: `eth_sendRawTransaction`, `eth_getTransactionByHash`, `eth_getTransactionCount` (ethereum.github.io/execution-apis).

### Part 3: ds-retries-idempotency, "Why can a retry charge you twice?"

**Teach.** After a timeout the natural move is to retry. But if the first attempt worked and only the reply was lost, the retry acts again. An operation is **idempotent** if doing it twice has the same effect as once. Make unsafe operations idempotent with an **idempotency key**: the client picks a unique key, and the server stores the result under it and returns that result on a repeat. Retries also have a crowd problem: many clients retrying at once can knock over a recovering server (a retry storm). The fixes are exponential backoff, jitter, and a cap on retries.

**Blockchain case.** An exchange's withdrawal sender times out sending 1 ether to Bob. If the retry builds a new transaction with the next nonce, the chain sees two valid transactions and Bob gets 2 ether. If it resends the same signed transaction, the same nonce makes it idempotent: the chain accepts only one transaction per nonce from an account. The same holds on Bitcoin, where an input can only be spent once. Retry storm: after an RPC provider outage, thousands of wallets retrying in lockstep keep it down.

**Animate.** Alice's balance on the exchange and Bob's wallet. A send, a lost reply, a retry with nonce 8 after nonce 7, and two payments landing. The same scene resending nonce 7: the second copy is rejected as already known. A crowd of wallets retrying against a recovering provider, then the same crowd with jittered backoff spreading out.

**Sim.** A withdrawal sender under random reply loss: new-nonce retries over-send, same-nonce resends send exactly once (assert). A retry-storm toy: load on a recovering server with fixed retries versus backoff with full jitter.

**Links.** The Blockchain short on the life of a transaction (nonces). The Go short on reorg-safe code. System Design shorts that use this idea (link by topic): withdrawals, API design, ledger.

**Sources.** Stripe API docs, "Idempotent requests". AWS Builders' Library, "Making retries safe with idempotent APIs" and "Timeouts, retries, and backoff with jitter". AWS Architecture blog, "Exponential Backoff And Jitter". ethereum.org, "Transactions" (the nonce).

### Part 4: ds-delivery-semantics, "Is exactly-once delivery possible?"

**Teach.** Three promises a messaging system can make: at most once (may lose), at least once (may duplicate), exactly once. Over an unreliable network, delivering a message exactly once is impossible in general. What systems actually offer is **effectively once processing**: at-least-once delivery plus idempotent or deduplicated handling, so duplicates cause no extra effect. The duplicate check must be saved in the same transaction as the effect. The trap: acknowledging a message before the work is saved loses it on a crash, and acknowledging after can repeat it.

**Blockchain case.** A deposit consumer reads new transfers from a queue and credits user balances. It crashes after crediting Alice's 5 coins but before acknowledging, so the transfer is delivered again. Credit it twice and the exchange loses money. Dedupe by the transfer's identity on the chain (transaction hash plus the log's place in its receipt; the block-wide log index can change in a reorg), and save that key in the same database transaction as the credit.

**Animate.** Transfers on a conveyor between the chain watcher and the credit service. Three lanes: one drops a deposit, one credits a deposit twice, and one has a stamp book of (hash, place in receipt) keys that rejects the repeat. A crash at the worst moment: credit saved, acknowledgement not sent, transfer redelivered.

**Sim.** A consumer with a crash at random points: ack-first loses deposits, ack-after credits some twice, ack-after with the dedup key in the same transaction credits each exactly once. Assert the totals.

**Links.** Part 3. The Blockchain short on exchange deposits. System Design shorts that use this idea (link by topic): queues, chain streaming.

**Sources.** Apache Kafka documentation, design section on message delivery semantics (kafka.apache.org). Tyler Treat, "You Cannot Have Exactly-Once Delivery" (bravenewgeek.com). Ethereum JSON-RPC specification, `eth_getLogs` (logs carry a transaction hash and log index).

### Part 5: ds-clocks, "Why can't servers trust their clocks?"

**Teach.** Each machine has its own clock, and they drift apart. NTP pulls them close but not exactly together, and can jump a clock backwards. Two kinds of clock: wall-clock time (for humans, can jump) and monotonic time (only moves forward, for measuring durations). The classic bug: **last write wins** by timestamp silently throws away a newer write from a server whose clock runs behind. Spanner's answer: TrueTime gives an uncertainty interval, and a commit waits it out.

**Blockchain case.** Block timestamps are set by whoever makes the block, within loose rules. Bitcoin accepts a timestamp above the median of the previous 11 blocks and not too far in the future, so consecutive blocks can go backwards in time. Ethereum ties each block's timestamp to its slot. Either way, order events by block number and position in the block, never by timestamps or a server's clock. Two indexer servers resolving a conflict by their own clocks reproduce the last-write-wins bug.

**Animate.** Three clocks on three servers ticking at slightly different speeds; a later write losing to an earlier one with a bigger timestamp. A row of Bitcoin blocks whose timestamps go 10:04, 10:01, 10:09, while their heights only go up. A wall clock jumping backwards beside a monotonic counter that keeps rising.

**Sim.** Two servers with clock skew writing the same key under last-write-wins: how often the truly later write is lost, at three skew values. A toy chain whose timestamps follow a median-of-11 rule: assert some timestamps decrease while heights never do.

**Links.** Part 4. System Design shorts that use this idea (link by topic): block indexer.

**Sources.** RFC 5905 (NTPv4). Corbett and others, "Spanner: Google's Globally-Distributed Database" (OSDI 2012), TrueTime section. Bitcoin developer guide on block headers and timestamps, and BIP-113 (median time past) (developer.bitcoin.org, github.com/bitcoin/bips). Ethereum consensus specs, `compute_timestamp_at_slot` (github.com/ethereum/consensus-specs; slot length "at the time of writing"). Go `time` package docs on monotonic clocks.

### Part 6: ds-logical-clocks, "How do you order events without a clock?"

**Teach.** What matters is often not when something happened but what could have caused what. Lamport's **happens-before**: A before B if they are on the same server in order, or A is a send and B the matching receive, or by chaining. A Lamport clock is a counter that respects happens-before, but two numbers can't tell you whether events were concurrent. A **vector clock** keeps one counter per server and tells "before", "after" and "concurrent" apart, so a store knows two writes conflict rather than one replacing the other.

**Blockchain case.** A chain is a logical clock everyone shares: (block height, transaction index, log index) puts every event in one agreed order, once the block is final. Before a transaction is in a block there is no such order. Each node's mempool sees transactions in a different order, and two transactions sent at once from different places are truly concurrent. Off-chain state (a withdrawal's status edited by two services) has no chain to order it, which is where vector clocks come in.

**Animate.** Three timelines with message arrows; Lamport counters ticking and jumping on receive; vector clocks as small boxes compared box by box. Two nodes' mempools listing the same three transactions in different orders. Then a block fixing one order for everyone, each event stamped with height and index.

**Sim.** Three processes exchanging messages: compute Lamport and vector timestamps. Assert every happens-before pair has smaller Lamport numbers, and that vector clocks find exactly the concurrent pairs (checked against a brute-force graph search). Two simulated mempools receiving gossip with random delay end up in different orders.

**Links.** Part 5. The Blockchain shorts on nodes and on the life of a transaction. System Design shorts that use this idea (link by topic): rollup sequencer.

**Sources.** Leslie Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System" (CACM 1978). Colin Fidge (1988) and Friedemann Mattern (1989) on vector time. DeCandia and others, "Dynamo" (SOSP 2007), section on vector clocks. ethereum.org, "Transactions" (mempool).

## Replication and consistency

### Part 7: ds-replication, "How does a database keep its copies in sync?"

**Teach.** Keep copies (replicas) so data survives a dead machine and reads can spread out. The common design: one **leader** takes writes and streams them to **followers**. Synchronous replication waits for a follower before saying "done" (safer, slower). Asynchronous doesn't wait (faster, but a leader crash can lose recent writes). Replication lag causes stale reads. Failover is the dangerous moment: promoting a follower that's behind loses writes, and an old leader coming back can cause split brain.

**Blockchain case.** Two kinds of replicas in one exchange. Its ledger database runs a leader and followers: promote a lagging follower after a crash and recent deposit credits vanish. And every chain node is a replica of the chain: a node that's a few blocks behind the head serves stale data. Alice sends a transaction, the app checks a lagging node, and it says "not found".

**Animate.** A ledger leader streaming writes to two followers; an async write lost when the leader crashes. A row of chain nodes at heights 1,000, 1,000 and 997; Alice's transaction in block 999 visible on two nodes and missing on the third.

**Sim.** Leader-follower toy with random replication delay: stale-read rate at different lags, and lost writes on a leader crash under sync versus async. Nodes with random lag behind the head: the share of lookups that miss a recent transaction.

**Links.** The Blockchain short on nodes. The Go short on storing data safely. System Design shorts that use this idea (link by topic): databases, RPC gateway.

**Sources.** PostgreSQL docs, "High Availability, Load Balancing, and Replication" (streaming replication, synchronous_commit). ethereum.org, "Nodes and clients" (syncing). Ethereum JSON-RPC specification, `eth_blockNumber` and `eth_syncing`.

### Part 8: ds-consistency-models, "What does consistent actually mean?"

**Teach.** "Consistent" means different promises in different systems. **Linearizable**: the system behaves as if there were one copy and every operation took effect at one instant. Weaker promises, each cheaper: sequential, causal (effects never appear before their causes), read-your-writes, monotonic reads (no going back in time), and eventual (replicas agree if writes stop). Each weaker model allows a specific anomaly; show one anomaly per model. Pick the weakest model your feature can tolerate.

**Blockchain case.** An app reads from RPC nodes behind a load balancer. Call one hits a node at height 1,000 and call two hits a node at 997, so the block number goes backwards (no monotonic reads). Alice's just-sent transaction is missing on the next call (no read-your-writes). The fixes: route a user to the same node, or ask for data "at least at block N". Separately, Ethereum's "latest", "safe" and "finalized" tags are a ladder of a different promise: how likely the data is to be undone by a reorg.

**Animate.** A ladder of models, each rung with its anomaly. The load-balanced app's block counter ticking 1,000 then 997. Alice's transaction appearing, disappearing, reappearing. A second ladder for block tags, from latest (may change) to finalized (very hard to undo).

**Sim.** A small history checker: given operations with start and end times, decide by brute force whether a linearizable order exists. Run it on three histories (linearizable, sequential only, stale read) and assert the verdicts. A load-balanced reader over lagging nodes: count backward block numbers with random routing versus sticky routing (assert zero with sticky).

**Links.** Part 7. The Blockchain short on finality. System Design shorts that use this idea (link by topic): RPC gateway, caching.

**Sources.** Jepsen, "Consistency Models" (jepsen.io/consistency). Herlihy and Wing, "Linearizability" (1990). Terry and others, "Session Guarantees for Weakly Consistent Replicated Data" (1994). ethereum.org on block tags (latest, safe, finalized). EIP-1898 (asking for state at a specific block).

### Part 9: ds-cap, "What does the CAP theorem really say?"

**Teach.** The precise claim: when a network partition cuts replicas apart, a system must either refuse some requests (stay consistent) or answer them with possibly stale data (stay available). It is not "pick any two of three": partitions aren't optional. Its "consistency" means linearizability, and its "availability" means every working node answers. PACELC adds the everyday trade-off: even without a partition, stronger consistency costs latency. Common mislabels, such as calling a database "CA".

**Blockchain case.** Chains make this choice too. A longest-chain chain (Bitcoin) keeps making blocks on both sides of a partition, so it stays available, and one side's blocks are reorged away when the partition heals. A BFT chain (CometBFT) halts on any side without two thirds of the votes, so it stays consistent. Ethereum does both: blocks keep coming (available), while finality stops until two thirds are back (consistent), with the inactivity leak eventually restoring it.

**Animate.** Two data centres with the cable cut and the two endings (refuse or answer stale). Then three chains split by the same cut: Bitcoin growing two branches and one being dropped on healing; a BFT chain freezing on both sides; Ethereum adding blocks while its finality line stops moving.

**Sim.** A partition toy with two node groups (60/40): blocks produced per side and blocks reorged after healing under longest-chain rules, versus a BFT rule where neither side has two thirds and nothing is produced. Assert no conflicting final blocks under the BFT rule.

**Links.** Part 8. The Blockchain shorts on forks, BFT quorums and Gasper. System Design shorts that use this idea (link by topic): databases.

**Sources.** Gilbert and Lynch, "Brewer's Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services" (2002). Eric Brewer, "CAP Twelve Years Later" (IEEE Computer 2012). Daniel Abadi, PACELC (IEEE Computer 2012). Neu, Tas and Tse, "Ebb-and-Flow Protocols: A Resolution of the Availability-Finality Dilemma" (IEEE S&P 2021). CometBFT docs on consensus and liveness. ethereum.org, proof-of-stake finality and the inactivity leak.

### Part 10: ds-quorums, "How do quorums keep copies honest?"

**Teach.** Leaderless replication: write to several replicas and read from several. With N copies, wait for W acknowledgements on a write and R answers on a read. If W + R > N, every read set overlaps every write set, so a read sees at least one copy of the latest write. Pick the newest by version. Read repair fixes stale copies. Sloppy quorums keep things available but break the overlap guarantee.

**Blockchain case.** A deposit service that trusts one RPC node trusts that node's bugs, lag and provider. Ask three nodes from different providers for the same thing at the same block (a balance, a receipt) and act only when two agree. That's a read quorum. If the nodes are only lagging or crashed, a majority works. Nodes that may lie need the bigger quorums of the Blockchain BFT shorts.

**Animate.** Five replicas, a write lighting up three, a read touching three others, the overlap glowing; W + R ≤ N missing the fresh copy. Then a deposit checker asking N1, N2 and N3 for Alice's receipt: two say "success", the lagging one says "not found", and the checker goes with the agreeing two.

**Sim.** For N = 3 and N = 5, enumerate every write set and read set; assert overlap exactly when W + R > N. Three nodes with random lag and one with occasional wrong answers: error rate trusting one node versus a 2-of-3 majority at a fixed block.

**Links.** Part 7. The Blockchain shorts on BFT quorums and nodes. System Design shorts that use this idea (link by topic): RPC gateway, rollup sequencer.

**Sources.** DeCandia and others, "Dynamo" (SOSP 2007), sections on quorums and sloppy quorums. Gifford, "Weighted Voting for Replicated Data" (SOSP 1979). Ethereum JSON-RPC specification, `eth_getTransactionReceipt` and block-number parameters.

### Part 11: ds-failure-detection, "How do thousands of nodes know who is alive?"

**Teach.** Every node pinging every other node doesn't scale: messages grow with the square of the cluster. Heartbeats can only ever say "suspected dead" (Part 2). Better ideas: the phi accrual detector turns heartbeat timing into a level of suspicion. **Gossip** spreads news like a rumour, each node telling a few random others, reaching everyone in about log(n) rounds. SWIM adds indirect pings. The trap: an overloaded node declared dead hands its work to the next node and overloads it too (cascading failure).

**Blockchain case.** A chain's peer-to-peer network runs on gossip. A new block or transaction is passed to a few peers, who pass it on, until every node has it. Ethereum's consensus layer uses libp2p's gossipsub, which keeps a small mesh of peers per topic and scores peers so that silent or spammy ones get dropped. That's failure detection and gossip in one.

**Animate.** A grid of nodes with all-to-all ping lines thickening into a mess. A new block spreading by gossip in rounds, the share of nodes that have it rising. A peer that stops forwarding losing score and being replaced in the mesh.

**Sim.** Gossip spread in networks of 100, 1,000 and 10,000 nodes, each forwarding to a few random peers: rounds until every node has the block, showing growth like log n. Message count per round, all-to-all versus gossip.

**Links.** Part 2. The Blockchain short on nodes. System Design shorts that use this idea (link by topic): node peer-to-peer layer, load balancing.

**Sources.** Das, Gupta and Motivala, "SWIM" (DSN 2002). Hayashibara and others, "The φ Accrual Failure Detector" (2004). libp2p gossipsub specification (github.com/libp2p/specs, pubsub/gossipsub). Ethereum consensus specs, p2p interface (gossip topics). Google SRE book, "Addressing Cascading Failures".

## Coordination

### Part 12: ds-leases-fencing, "Why can two servers both think they lead?"

**Teach.** Many jobs need exactly one worker: one leader, one lock holder, one sender. A **lease** is a lock that expires, so a crashed holder can't block everyone. But a holder can pause (a garbage collector stall, a slow disk) past its lease without knowing, then wake and act as if it still holds it: two writers, corrupted data. The fix is a **fencing token**: every lease comes with a number that only grows, and the storage refuses any write with a smaller number than one it has seen.

**Blockchain case.** A staking operator runs a backup machine with the same validator key "for redundancy". The main machine freezes, the backup takes over, then the main one wakes up, and both sign. That's two conflicting votes for one slot: the validator is slashed (the Blockchain short on staking risks). The defences are the same idea as fencing. A **slashing protection database** records what the key has signed and refuses to sign anything that conflicts. **Doppelganger protection** makes a starting validator wait and watch the network for its own key before it signs.

**Animate.** S1 holding a lease, freezing, S2 taking over, S1 waking and writing: two conflicting edits. The same with tokens 33 and 34, and storage rejecting 33. Then V1's two machines: the backup signs, the frozen main one wakes and signs too, and a slashing banner appears. The replay: a shared slashing protection record refusing the second signature.

**Sim.** A lock service plus storage with random pauses: double writes without fencing, zero with fencing (assert). A validator pair with failover and random pauses: double-sign count without protection, zero with a shared signing record (assert).

**Links.** Part 5. The Blockchain shorts on staking risks and proof of stake. System Design shorts that use this idea (link by topic): validator fleet.

**Sources.** Martin Kleppmann, "How to do distributed locking" (martin.kleppmann.com, 2016). Burrows, "The Chubby lock service" (OSDI 2006), sequencers section. EIP-3076 (slashing protection interchange format). Lighthouse book, "Doppelganger Protection" (lighthouse-book.sigmaprime.io). Web3Signer docs on slashing protection, as a named remote signer.

### Part 13: ds-raft, "How does Raft agree on one log?"

**Teach.** Raft keeps a replicated log identical on a majority of servers, which turns any deterministic service into a fault-tolerant one (state machine replication). Time is split into **terms**, each with at most one leader. A follower that hears nothing starts an election, and a majority vote makes it leader. Election timeouts are randomised to avoid split votes. The leader appends entries, and an entry is committed once a majority stores it. A candidate can't win without the newest committed entries, so committed entries are never lost. Raft tolerates crashes, not lies: five servers survive two crashes.

**Blockchain case.** Raft runs inside blockchain infrastructure where the machines trust each other but crash. For example, a rollup team can keep one active sequencer with standbys ready, using Raft to decide which one is active, so a crash never leaves two sequencers or none (verify a real example, such as Optimism's op-conductor, from its docs before naming it). Then the classic interview comparison: Raft (crash faults, a majority, one operator) against Tendermint (lying validators, two thirds, many operators).

**Animate.** Five servers; the leader's heartbeat stopping; one follower's timer running out first; votes flowing to it; a new term on every server. Entries turning committed when three of five hold them. Then three sequencers with one active: it crashes and a standby takes over under a new term. A side-by-side card: Raft versus Tendermint, faults tolerated and quorum size.

**Sim.** A compact Raft toy (elections and log replication, no snapshots) over random crashes and message loss. Assert election safety (at most one leader per term) and log matching (committed entries never change) over many seeded runs.

**Links.** Parts 2, 10 and 12. The Blockchain shorts on sequencers, BFT quorums and BFT voting. System Design shorts that use this idea (link by topic): rollup sequencer.

**Sources.** Ongaro and Ousterhout, "In Search of an Understandable Consensus Algorithm (Extended Version)" (USENIX ATC 2014), and raft.github.io. Optimism docs on op-conductor (docs.optimism.io), if they confirm the Raft use. CometBFT docs on Tendermint consensus. etcd docs, as a named Raft user.

## Data at scale

### Part 14: ds-sharding, "How do you split data across machines?"

**Teach.** When data or writes outgrow one machine, split them into **shards**. By key range: good for range scans, but one busy range gets hot. By hash of the key: spreads load evenly, but range scans have to ask every shard. A hot key defeats both. Rebalancing: `hash mod N` moves almost every key when N changes, while **consistent hashing** moves only about 1/N of them. Cross-shard queries and transactions get expensive (Part 16).

**Blockchain case.** An indexer stores every token transfer, billions of rows. Shard by block range, and the newest shard takes all the writes. Shard by hash of the address, and writes spread out, but a few addresses (an exchange's hot wallet, the USDT contract) are hot keys with a huge share of the traffic. "All transfers for this address" stays on one shard, while "all transfers in this block" has to ask every shard.

**Animate.** A transfers table cut into block ranges, with the newest range glowing hot. The same table hashed by address onto a ring of servers; adding a server takes one arc and only those keys move. One address's shard glowing from a flood of transfers. The `mod N` version with nearly every key moving.

**Sim.** 100,000 keys: the share that moves going from 10 to 11 servers under `mod N` versus consistent hashing with virtual nodes (assert about 91% versus about 9%). Transfers drawn from a skewed (Zipf-like) address distribution: load on the hottest shard versus the average.

**Links.** Part 7. The Go short on fetching a million blocks. System Design shorts that use this idea (link by topic): databases, block indexer.

**Sources.** Karger and others, "Consistent Hashing and Random Trees" (STOC 1997). DeCandia and others, "Dynamo", partitioning section. PostgreSQL docs, "Table Partitioning", or Citus docs on distributed tables, as a named example.

### Part 15: ds-transactions, "What does a transaction really promise?"

**Teach.** ACID: atomic (all or nothing), consistent (your rules hold), isolated (concurrent transactions don't see each other's half-done work, to some degree), durable (committed means saved). Isolation comes in levels. Read committed allows a **lost update**. Snapshot isolation (Postgres's Repeatable Read) prevents that but allows **write skew**. Serializable prevents both, at a cost in aborts or waiting. The default level is usually not serializable (check the docs).

**Blockchain case.** Two parts of one exchange. Its ledger: Alice has 5 ether, and two withdrawal requests of 4 ether arrive at once. Each checks the balance, sees 5, and passes, and Alice withdraws 8. That's a lost update or write skew, depending on how balances are stored. Fixes: serializable isolation, a row lock on the balance, or a constraint that rejects a negative balance. And the chain itself: an EVM transaction is atomic (a revert undoes everything), and the chain runs transactions in one order, which is the strongest isolation there is. Solana gets parallelism back by locking the accounts each transaction declares.

**Animate.** Two withdrawal transactions on two timelines reading the same balance of 5, both passing, the balance ending at −3. The same race under serializable, with one aborting and retrying. Then a block of EVM transactions running one after another, and a Solana block running non-overlapping transactions side by side.

**Sim.** Interleavings of the double withdrawal under toy read committed, snapshot and serializable rules: count overdrafts per level and assert zero under serializable and with a row lock.

**Links.** The Go short on storing data safely. The Blockchain short on Solana. System Design shorts that use this idea (link by topic): ledger, withdrawals.

**Sources.** PostgreSQL docs, "Transaction Isolation" and "Explicit Locking". Berenson and others, "A Critique of ANSI SQL Isolation Levels" (SIGMOD 1995). Ports and Grittner, "Serializable Snapshot Isolation in PostgreSQL" (VLDB 2012). Solana docs on transactions and account locks. ethereum.org on transactions (atomic execution, reverts).

### Part 16: ds-distributed-transactions, "How do you commit across two databases?"

**Teach.** A change spanning two systems needs both parts or neither. **Two-phase commit**: a coordinator asks every participant to prepare, then tells them all to commit. Its weakness: if the coordinator dies after "prepare", participants are stuck holding locks (it blocks). **Sagas** split the work into local steps, each with a compensating step that runs if a later step fails. They never block, but others can see the in-between state. The **transactional outbox**: write the change and the message to send in one local transaction, and publish the message afterwards.

**Blockchain case.** An exchange can't run two-phase commit with a blockchain: the chain won't "prepare" and wait. So a withdrawal is a saga. Hold the funds in the ledger and write an outbox row, in one transaction. Then send on chain, and wait for finality. Then either settle the hold, or, if the transaction fails or is dropped, release it. Bridges face the same problem between two chains with no coordinator at all. Hashed time locks make a swap all-or-nothing using a secret and two deadlines.

**Animate.** A coordinator and two databases: prepare, yes, commit; then the coordinator crashing between phases with locks frozen. The withdrawal saga as a row of stations, with the chain step failing and the release step running back. An outbox row and a ledger hold written together, and a relay sending from the outbox.

**Sim.** Two-phase commit with a coordinator crash at a random point: count blocked participants. A withdrawal saga with random chain failures and crashes: assert every withdrawal ends settled or released, never both and never neither.

**Links.** Parts 4 and 15. The Blockchain shorts on bridges and on Lightning (hashed time locks). System Design shorts that use this idea (link by topic): withdrawals, payment flow, cross-chain relayer.

**Sources.** Gray and Lamport, "Consensus on Transaction Commit" (2006). Garcia-Molina and Salem, "Sagas" (SIGMOD 1987). microservices.io, "Saga" and "Transactional outbox" patterns. BIP-199 (hashed time-locked contracts).

### Part 17: ds-logs, "Why do so many systems run on a log?"

**Teach.** An append-only **log** of events in order is the simplest shared truth: writers append, readers read at their own pace and remember an **offset**. Replaying the log rebuilds any state, so a new service can be built from history. Raft (Part 13) replicates a log, a database's write-ahead log is one, and Kafka is a log as a service. Split a log into partitions to scale, and ordering then holds only within a partition, so pick the key whose order matters. Consumer groups share partitions. Retention and compaction decide how much history stays.

**Blockchain case.** A chain is a replicated log: blocks are the entries and block height is the offset. A full node syncing from genesis is a reader replaying the log to rebuild state. An indexer is a consumer that keeps its offset (the last block it processed) and catches up after a restart. Unlike Kafka, the chain's log can rewrite its newest entries in a reorg, so the consumer must handle that (the Go short on reorg-safe code). Inside a data platform, the indexer republishes transfers into its own log, partitioned by address, so each address's events stay in order.

**Animate.** A tape of blocks growing on the right; three readers at different heights; a new node starting at zero and catching up. The tape's last two entries swapping in a reorg, and a reader stepping back. Transfers fanning into four partitions by address, each address's events staying in order.

**Sim.** Events for several addresses hashed into partitions: assert per-address order holds and global order doesn't. Rebuild balances by replaying from offset zero and assert they match the live state, including after a simulated two-block reorg.

**Links.** Parts 4 and 13. The Blockchain short on forks. The Go shorts on reorg-safe code and fetching a million blocks. System Design shorts that use this idea (link by topic): chain streaming, block indexer, queues.

**Sources.** Jay Kreps, "The Log: What every software engineer should know about real-time data's unifying abstraction" (LinkedIn Engineering, 2013). Apache Kafka documentation, introduction and design. ethereum.org, "Nodes and clients" (sync modes).

### Part 18: ds-backpressure, "What happens when work arrives faster than you can do it?"

**Teach.** When arrivals outrun service, a queue grows without limit and latency climbs. **Little's law**: average items in the system = arrival rate × average time in the system. Near full utilisation, waiting explodes: going from 80% to 95% busy multiplies the wait several times. Three answers: **backpressure** (a bounded queue that makes the sender wait or refuses), **load shedding** (reject the excess early and cheaply), and **circuit breakers** (stop calling a failing dependency for a while). An unbounded queue turns an overload into an outage later.

**Blockchain case.** A chain lives with this every day. Block space is limited, so the mempool is a bounded queue: when it's full, nodes drop the lowest-fee transactions, which is load shedding by price. On Ethereum, EIP-1559 raises the base fee when blocks run full and lowers it when they're empty, which is backpressure through price. Around the chain: RPC providers answer floods with HTTP 429, and an indexer falling behind the head during a spike is a backlog that must drain.

**Animate.** A conveyor feeding a worker, boxes piling up, a latency meter climbing. A bounded mempool with a fee line, the cheapest transactions falling off the bottom as new ones arrive. A base-fee meter rising block by block while blocks stay full, then falling as demand eases. A utilisation dial and the wait-time curve shooting up past 80%.

**Sim.** A single-server queue at 50% to 99% utilisation: average wait checked against the M/M/1 formula ρ/(1 − ρ) service times. A toy EIP-1559 update over a run of full and empty blocks (the base fee rule from the EIP): assert the fee rises at most 12.5% per full block and falls when blocks are below target.

**Links.** Part 3 (retry storms). The Go short on worker pools. The Blockchain short on the life of a transaction. System Design shorts that use this idea (link by topic): queues, rate limiting, chain streaming.

**Sources.** John D. C. Little, "A Proof for the Queuing Formula: L = λW" (1961), or a reputable summary. Google SRE book, "Handling Overload". AWS Builders' Library, "Using load shedding to avoid overload". EIP-1559 (base fee update rule). Geth docs on the transaction pool (limits and eviction), as a named example. Martin Fowler, "CircuitBreaker".
