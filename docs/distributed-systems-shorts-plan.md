# Distributed Systems series: plan (2026-12-22)

A new playlist, **Distributed Systems** (id `distributed-systems`), of 18 parts from beginner to advanced. It covers the ideas behind the infrastructure roles in the job tracker (`~/Coding/blockchain-ecosystem/docs/job-market-summary.md`). Distributed systems is the most-requested skill after the languages, named in 25 of the 123 realistic roles, and it sits under the Kafka and Postgres asks too. The roles are nodes, indexers, wallets and payment rails at Coinbase, Robinhood, Stripe and Tempo, Helius, Chainlink, Matter Labs and Anza.

The shorts are **conceptual explainers**, not a course in any tool. Each part teaches one idea, why it matters, and the classic trap, with animation doing most of the teaching. Kafka, Postgres, etcd and similar tools appear only as named examples of an idea, never as a walkthrough. Numbers come from small Python simulations that the checker runs.

This playlist teaches the ideas. The **System Design** playlist (`docs/system-design-shorts-plan.md`) puts them to work. Build this one first.

## Series rules

- **One idea per part, built from earlier parts.** Each part names the earlier part it builds on in one sentence ("Part three showed why a retry can run twice"), and never reteaches it. Later parts are not named, except as "a later part".
- **Cross-playlist pointers.** Point to a short in another playlist in one sentence and a source link; do not reteach it. **Name another playlist's short by its topic, never by its part number** ("the Blockchain short on BFT quorums"), because inserts renumber playlists. The shorts this series leans on:
  - `bc-consensus` (How do strangers agree without a boss?): safety, liveness, FLP.
  - `bc-bft-quorums` (Why does BFT need two thirds of the votes?): quorums when nodes can lie.
  - `bc-forks` (What happens when two blocks arrive at once?): a chain that rewrites its recent past.
  - `bc-nodes` (What does a node actually do?): gossip between nodes.
  - `go-context-select` (How do you stop Go code on time?): timeouts in code.
  - `go-worker-pool` (How do you fetch a million blocks safely?): bounded concurrency.
  - `go-postgres` (How does a Go service store data safely?): transactions from a service.
  - `go-reorg-safe` (How does Go code survive a reorg?): idempotent writes in practice.
  Links use `https://imranpollob.com/shorts/<slug>/`.
- **Crash faults here, lying nodes in Blockchain.** Every part assumes nodes may crash, pause or lose messages, but do not lie. Say so where it matters (Raft, quorums), and point to the Blockchain BFT shorts for nodes that lie.
- **Shared cast.** Clients are Alice and Bob. Servers are S1, S2, S3, and so on. A network fault is shown as a cut cable or a pause, never as a person. Mallory does not appear: this series is about faults, not attacks.
- **Shared vocabulary.** Use these words the same way everywhere: node, replica, leader, follower, request, response, timeout, retry, idempotent, partition (network), shard (data), quorum, log, offset, commit, linearizable, eventually consistent, lease, term.
- **Two meanings of partition.** A network partition is a cut between nodes. Data partitioning is called **sharding** in this series, to keep the two apart.
- **Claims about real systems need a fetched source.** For example, how Kafka orders messages, what Postgres's isolation levels allow, how Spanner's TrueTime works, or what DynamoDB promises. Use the system's own documentation or the original paper. Version-dependent defaults (Kafka's delivery settings, Postgres's default isolation level) need "at the time of writing" or no number.
- **Interview focus without an interview line.** The quiz asks the questions an interviewer would ask. The recap has no "in an interview, say" line.
- Tags: `[distributed-systems, interviews]`.
- `draft: false`.

## Final order and dates

**Proposed dates (to confirm):** three a day in the free slots after the Blockchain playlist. Parts 1 and 2 go on 2026-12-13 at 12:00 and 18:00 UTC. Parts 3 to 17 go on 2026-12-14 to 12-18 at 06:00, 12:00 and 18:00. Part 18 goes on 2026-12-19 at 06:00. No other shorts are dated 12-14 to 12-19.

| Part | Slug | Title | Date (UTC) | Music |
|---|---|---|---|---|
| 1 | ds-why-distributed | Why split a system across machines? | 12-13 12:00 | acoustic |
| 2 | ds-partial-failure | Why is a timeout not an answer? | 12-13 18:00 | chillhop |
| 3 | ds-retries-idempotency | Why can a retry charge you twice? | 12-14 06:00 | deep-house |
| 4 | ds-delivery-semantics | Is exactly-once delivery possible? | 12-14 12:00 | focus |
| 5 | ds-clocks | Why can't servers trust their clocks? | 12-14 18:00 | lofi-house |
| 6 | ds-logical-clocks | How do you order events without a clock? | 12-15 06:00 | marimba |
| 7 | ds-replication | How does a database keep its copies in sync? | 12-15 12:00 | space-star-sequencer |
| 8 | ds-consistency-models | What does consistent actually mean? | 12-15 18:00 | zen-lullaby-gears |
| 9 | ds-cap | What does the CAP theorem really say? | 12-16 06:00 | acoustic |
| 10 | ds-quorums | How do quorums keep copies honest? | 12-16 12:00 | chillhop |
| 11 | ds-failure-detection | How do thousands of nodes know who is alive? | 12-16 18:00 | deep-house |
| 12 | ds-leases-fencing | Why can two servers both think they lead? | 12-17 06:00 | focus |
| 13 | ds-raft | How does Raft agree on one log? | 12-17 12:00 | lofi-house |
| 14 | ds-sharding | How do you split data across machines? | 12-17 18:00 | marimba |
| 15 | ds-transactions | What does a transaction really promise? | 12-18 06:00 | space-star-sequencer |
| 16 | ds-distributed-transactions | How do you commit across two databases? | 12-18 12:00 | zen-lullaby-gears |
| 17 | ds-logs | Why do so many systems run on a log? | 12-18 18:00 | acoustic |
| 18 | ds-backpressure | What happens when work arrives faster than you can do it? | 12-19 06:00 | chillhop |

The date field is `2026-12-DDTHH:00:00Z`.

---

## Foundations

### Part 1: ds-why-distributed, "Why split a system across machines?"

**Teach.** One machine is simple: one clock, one memory, and it either works or it doesn't. Three reasons to use many: more load than one machine can take, staying up when a machine dies, and being near users far apart. The price is **partial failure**: some parts work while others don't, and you can't always tell which. The fallacies of distributed computing (the network is reliable, latency is zero, bandwidth is infinite, and so on). When one big machine plus a backup is the right answer.

**Animate.** One server under rising load, its queue overflowing. Copies spreading the load. One copy going dark while the others carry on. A request crossing an ocean, timed against one in the same rack. The fallacies as a checklist, each struck through by a short failure.

**Sim.** A toy capacity model: requests per second against one server versus three (with one failed), showing headroom. A latency table for same-rack versus cross-continent round trips. The numbers are illustrative: label them, or take them from a cited source.

**Sources.** Peter Deutsch and others, "Fallacies of Distributed Computing" (as summarised by Arnon Rotem-Gal-Oz's paper, or a reputable copy). AWS Builders' Library, "Challenges with distributed systems". Google SRE book, chapter on the production environment (sre.google).

### Part 2: ds-partial-failure, "Why is a timeout not an answer?"

**Teach.** Alice's request to S1 gets no reply. Four possibilities: the request was lost, S1 is slow, S1 crashed before acting, or S1 acted and the reply was lost. From Alice's side they all look the same. A timeout is a guess, not a fact: too short and you give up on slow but healthy servers; too long and users wait. The two generals problem: no number of messages over a lossy link makes both sides certain. What you do instead: design so that not knowing is safe (Part 3).

**Animate.** Four versions of the same request, side by side, each failing at a different point, all ending in the same silence on Alice's screen. A timeout dial sliding between "gives up on healthy servers" and "users wait forever". Two generals sending messengers back and forth, never both sure.

**Sim.** A toy network with random delay and loss. Measure how often a fixed timeout wrongly declares a healthy server dead, at three timeout values. Show the trade-off curve.

**Links.** The Blockchain short on consensus (FLP and partial synchrony) for why a delay limit matters.

**Sources.** AWS Builders' Library, "Timeouts, retries, and backoff with jitter". Jim Gray's description of the two generals problem ("Notes on Data Base Operating Systems", 1978) or a reputable summary. Kleppmann and others, Cambridge "Concurrent and Distributed Systems" lecture notes (cl.cam.ac.uk), section on the two generals.

### Part 3: ds-retries-idempotency, "Why can a retry charge you twice?"

**Teach.** After a timeout the natural move is to retry. But if S1 acted and only the reply was lost, the retry acts again: two charges, two emails, two withdrawals. An operation is **idempotent** if doing it twice has the same effect as once. Make unsafe operations idempotent with an **idempotency key**: the client picks a unique key, and the server stores the result under it and returns that result on a repeat. Retries also have a crowd problem: many clients retrying at once can knock over a recovering server (a retry storm). The fixes are exponential backoff, jitter, and a cap on retries.

**Animate.** Alice pays, the reply is lost, she retries, and the balance drops twice. The same scene with a key: the second request finds the stored result and the balance drops once. A crowd of clients retrying in lockstep against a recovering server, then the same crowd with jittered backoff spreading out.

**Sim.** A charge service with and without idempotency keys, under random reply loss; assert exactly one charge with keys. A retry-storm toy: load on a recovering server with fixed retries versus backoff with full jitter.

**Links.** The Go short on reorg-safe code for idempotent writes in practice.

**Sources.** Stripe API docs, "Idempotent requests". Stripe blog, "Designing robust and predictable APIs with idempotency". AWS Builders' Library, "Making retries safe with idempotent APIs" and "Timeouts, retries, and backoff with jitter". AWS Architecture blog, "Exponential Backoff And Jitter".

### Part 4: ds-delivery-semantics, "Is exactly-once delivery possible?"

**Teach.** Three promises a messaging system can make: at most once (may lose), at least once (may duplicate), exactly once. Over an unreliable network, delivering a message exactly once is impossible in general. What systems actually offer is **effectively once processing**: at-least-once delivery plus idempotent or deduplicated handling, so duplicates cause no extra effect. Where the duplicate check lives matters: it has to be saved in the same transaction as the effect. The trap: acknowledging a message before the work is saved loses it on a crash, and acknowledging after can repeat it.

**Animate.** A message on a conveyor between a producer and a consumer. Three lanes: one drops some messages, one delivers some twice, one delivers twice but the consumer's stamp book rejects the repeat. A crash at the worst moment: work done, acknowledgement not sent, message redelivered.

**Sim.** A consumer with a crash at random points: ack-first loses messages, ack-after duplicates them, ack-after with a dedup table saved in the same transaction ends with each effect exactly once. Assert the counts.

**Links.** Part 3.

**Sources.** Apache Kafka documentation, design section on message delivery semantics (kafka.apache.org). Confluent blog, "Exactly-Once Semantics Are Possible: Here's How Kafka Does It" (as a named example, with "at the time of writing"). Tyler Treat, "You Cannot Have Exactly-Once Delivery" (bravenewgeek.com).

### Part 5: ds-clocks, "Why can't servers trust their clocks?"

**Teach.** Each machine has its own clock, and they drift apart. NTP pulls them close, but not exactly together, and can even jump a clock backwards. Two kinds of clock: wall-clock time (for humans, can jump) and monotonic time (only moves forward, for measuring durations). The classic bug: **last write wins** by timestamp silently throws away a newer write from a server whose clock runs behind. Spanner's answer: TrueTime gives an uncertainty interval, and a commit waits out the uncertainty.

**Animate.** Three clocks on three servers ticking at slightly different speeds. Two writes to the same key: the later one carries an earlier timestamp and loses. A wall clock jumping backwards while a monotonic counter keeps rising. A TrueTime interval as a shaded band, and a commit waiting until the band has passed.

**Sim.** Two servers with clock skew writing the same key under last-write-wins; count how often the truly later write is lost, at three skew values. A duration measured with a wall clock that jumps (negative time) versus a monotonic clock.

**Sources.** RFC 5905 (NTPv4). Corbett and others, "Spanner: Google's Globally-Distributed Database" (OSDI 2012), TrueTime section. Go `time` package docs on monotonic clocks (pkg.go.dev/time), as a concrete example. Kleppmann's Cambridge lecture notes on physical clocks.

### Part 6: ds-logical-clocks, "How do you order events without a clock?"

**Teach.** What matters is often not when something happened but what could have caused what. Lamport's **happens-before**: A before B if they are on the same server in order, or A is a send and B the matching receive, or by chaining. A Lamport clock is a counter that respects happens-before, but two numbers can't tell you whether events were concurrent. A **vector clock** keeps one counter per server and can tell "before", "after" and "concurrent" apart. That's how a store knows two writes conflict rather than one replacing the other.

**Animate.** Three timelines with messages as arrows between them. Lamport counters ticking up and jumping on receive. Vector clocks as three small boxes per event, compared box by box. Two concurrent writes flagged as a conflict instead of one silently winning.

**Sim.** Simulate three processes exchanging messages; compute Lamport and vector timestamps; assert that every happens-before pair has smaller Lamport numbers, and that vector clocks find exactly the concurrent pairs (checked against a brute-force graph search).

**Links.** Part 5.

**Sources.** Leslie Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System" (CACM 1978, lamport.azurewebsites.net). Colin Fidge (1988) and Friedemann Mattern (1989) on vector time. DeCandia and others, "Dynamo: Amazon's Highly Available Key-value Store" (SOSP 2007), section on vector clocks.

## Replication and consistency

### Part 7: ds-replication, "How does a database keep its copies in sync?"

**Teach.** Keep copies (replicas) so data survives a dead machine and reads can spread out. The common design: one **leader** takes writes and streams them to **followers**. Synchronous replication waits for a follower before saying "done" (safer, slower). Asynchronous doesn't wait (faster, but a leader crash can lose recent writes). Replication lag causes stale reads: Alice writes, then reads from a follower that hasn't caught up, and her write seems gone. Failover is the dangerous moment: promoting a follower that's behind loses writes, and an old leader that comes back can cause split brain.

**Animate.** A leader with a log, writes streaming to two followers. A sync write waiting for a tick from a follower before the reply. An async write replying at once, then the leader crashing before the follower got it, and the write vanishing. Alice reading from a lagging follower and not seeing her own change.

**Sim.** Leader-follower toy with random replication delay: measure stale-read rate at different lags, and count lost writes on a leader crash under sync versus async.

**Links.** The Go short on storing data safely from a service.

**Sources.** PostgreSQL docs, "High Availability, Load Balancing, and Replication" (streaming replication, synchronous_commit). MySQL docs on semisynchronous replication, as a second named example. Kleppmann's Cambridge lecture notes on replication.

### Part 8: ds-consistency-models, "What does consistent actually mean?"

**Teach.** "Consistent" means different promises in different systems. **Linearizable**: the system behaves as if there were one copy and every operation took effect at one instant, so once a write is seen, nobody sees older data. Weaker promises, each cheaper: sequential, causal (effects never appear before their causes), read-your-writes, monotonic reads, and eventual (replicas agree if writes stop). Each weaker model allows a specific anomaly; show one anomaly per model. Pick the weakest model your feature can tolerate.

**Animate.** A ladder of models from strongest to weakest. On each rung, a short scene of the anomaly it allows: Bob seeing a reply before the post it answers (no causal), Alice's own write disappearing (no read-your-writes), a value going backwards between refreshes (no monotonic reads).

**Sim.** A small history checker: given a list of operations with start and end times, decide by brute force whether a linearizable order exists. Run it on three histories (one linearizable, one only sequential, one stale read) and assert the verdicts.

**Links.** Part 7.

**Sources.** Jepsen, "Consistency Models" (jepsen.io/consistency), including its map of models. Herlihy and Wing, "Linearizability: A Correctness Condition for Concurrent Objects" (1990). Terry and others, "Session Guarantees for Weakly Consistent Replicated Data" (1994).

### Part 9: ds-cap, "What does the CAP theorem really say?"

**Teach.** The precise claim: when a network partition cuts replicas apart, a system must either refuse some requests (stay consistent) or answer them with possibly stale data (stay available). It is not "pick any two of three": partitions aren't optional. Its "consistency" means linearizability, and its "availability" means every working node answers. PACELC adds the everyday trade-off: even without a partition, stronger consistency costs latency. Common mislabels, such as calling a database "CA".

**Animate.** Two data centres with a cable between them; the cable cut; a write arriving on one side. Two endings: the far side refuses reads (consistent), or it answers with old data (available). A second scene with the cable fine, where a strong read waits for the far side and a weak read answers at once.

**Sim.** A two-replica toy under a partition: a CP mode that rejects requests on the minority side and an AP mode that answers with stale values. Count rejected requests versus stale answers over the partition.

**Links.** Part 8.

**Sources.** Gilbert and Lynch, "Brewer's Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services" (2002). Eric Brewer, "CAP Twelve Years Later: How the Rules Have Changed" (IEEE Computer 2012). Daniel Abadi, "Consistency Tradeoffs in Modern Distributed Database System Design" (IEEE Computer 2012, PACELC). Kleppmann, "Please stop calling databases CP or AP" (martin.kleppmann.com, 2015).

### Part 10: ds-quorums, "How do quorums keep copies honest?"

**Teach.** Leaderless replication: write to several replicas and read from several. With N copies, wait for W acknowledgements on a write and R answers on a read. If W + R > N, every read set overlaps every write set, so a read sees at least one copy of the latest write. Pick the newest by version. Read repair and anti-entropy fix stale copies in the background. Sloppy quorums (writing to stand-ins during an outage) keep things available but break the overlap guarantee. Majority quorums of crashed-but-honest nodes are the crash-fault version of the Blockchain short on BFT quorums.

**Animate.** Five replicas as boxes. A write lighting up three, a read touching three others, the overlap glowing. W + R ≤ N: a read that misses every fresh copy. Read repair copying the newest version onto a stale replica.

**Sim.** For N = 3 and N = 5, enumerate every write set and read set of the given sizes; assert overlap exactly when W + R > N. A random-failure toy measuring stale-read rate for a few (W, R) choices.

**Links.** Part 7. The Blockchain short on BFT quorums, for the version where nodes can lie (two thirds instead of a majority).

**Sources.** DeCandia and others, "Dynamo" (SOSP 2007), sections on quorums, sloppy quorums and hinted handoff. Apache Cassandra docs on consistency levels (cassandra.apache.org), as a named example. Gifford, "Weighted Voting for Replicated Data" (SOSP 1979).

### Part 11: ds-failure-detection, "How do thousands of nodes know who is alive?"

**Teach.** Every node pinging every other node doesn't scale: the messages grow with the square of the cluster. Heartbeats and timeouts can only ever say "suspected dead" (Part 2). Two better ideas: the phi accrual detector turns heartbeat timing into a level of suspicion instead of yes or no. Gossip spreads membership news like a rumour, each node telling a few random others, reaching everyone in about log(n) rounds. SWIM combines indirect pings (asking others to check a node) with gossip. The trap: a slow or overloaded node gets declared dead and removed, its work moves elsewhere and overloads the next node (cascading failure).

**Animate.** A grid of nodes with all-to-all ping lines thickening into a mess. A rumour spreading by gossip in rounds, the infected share rising. One slow node marked suspect, then checked by two others before being declared dead.

**Sim.** Gossip spread in a cluster of 1,000 nodes, each telling 3 random peers per round; record rounds until everyone knows, over many runs. Repeat for 100 and 10,000 nodes to show the rounds grow like log n. Message count per round for all-to-all versus gossip.

**Links.** Part 2. The Blockchain short on nodes, where gossip spreads blocks and transactions.

**Sources.** Das, Gupta and Motivala, "SWIM: Scalable Weakly-consistent Infection-style Process Group Membership Protocol" (DSN 2002). Hayashibara and others, "The φ Accrual Failure Detector" (2004). HashiCorp memberlist or Serf docs, as a named SWIM implementation. Google SRE book, "Addressing Cascading Failures".

## Coordination

### Part 12: ds-leases-fencing, "Why can two servers both think they lead?"

**Teach.** Many jobs need exactly one worker: one leader, one lock holder, one cron runner. A **lease** is a lock that expires, so a crashed holder can't block everyone forever. But a holder can pause (a garbage collector stall, a slow disk, a laptop lid) past its lease without knowing, then wake up and act as if it still holds it. Two writers, corrupted data. The fix is a **fencing token**: every lease grant comes with a number that only grows, and the storage refuses any write carrying a smaller number than one it has seen.

**Animate.** S1 holds a lease, then freezes. The lease runs out and S2 takes it. S1 wakes and writes, and the data gets two conflicting edits. The same scene with tokens: S2's write carries 34, S1's late write carries 33, and storage rejects it.

**Sim.** A lock service plus storage, with random pauses; without fencing count corrupting double writes, with fencing assert zero.

**Links.** Part 5 (why a lease can't rely on synchronised clocks).

**Sources.** Martin Kleppmann, "How to do distributed locking" (martin.kleppmann.com, 2016). Mike Burrows, "The Chubby lock service for loosely-coupled distributed systems" (OSDI 2006), sequencers section. etcd docs on leases (etcd.io), as a named example.

### Part 13: ds-raft, "How does Raft agree on one log?"

**Teach.** Raft keeps a replicated log identical on a majority of servers, which turns any deterministic service into a fault-tolerant one (state machine replication). Time is split into **terms**, each with at most one leader. Leader election: a follower that hears nothing starts an election, and a majority vote makes it leader. Election timeouts are randomised to avoid split votes. Log replication: the leader appends entries and sends them out, and an entry is committed once a majority stores it. Safety: a candidate can't win without the newest committed entries, so committed entries are never lost. Raft tolerates crashes, not lies: five servers survive two crashes.

**Animate.** Five servers; the leader's heartbeat stopping; one follower's timer running out first; votes flowing to it; a new term number on every server. Entries flowing from the leader, turning committed when three of five hold them. A crashed server rejoining and its log being brought back in line.

**Sim.** A compact Raft toy (elections and log replication, no snapshots) over random crashes and message loss. Assert election safety (at most one leader per term) and log matching (committed entries never change) over many seeded runs.

**Links.** Parts 2, 10 and 12. The Blockchain shorts on BFT quorums and BFT voting, for the version where nodes can lie.

**Sources.** Ongaro and Ousterhout, "In Search of an Understandable Consensus Algorithm (Extended Version)" (USENIX ATC 2014), and raft.github.io (with its visualisation). etcd docs, as a named Raft user. Lamport, "Paxos Made Simple" (2001), only as the predecessor.

## Data at scale

### Part 14: ds-sharding, "How do you split data across machines?"

**Teach.** When data or writes outgrow one machine, split them into **shards**. By key range: good for range scans, but one busy range gets hot. By hash of the key: spreads load evenly, but range scans have to ask every shard. A hot key (one celebrity, one popular token contract) defeats both. Rebalancing: the naive `hash mod N` moves almost every key when N changes, while **consistent hashing** moves only about 1/N of the keys. Cross-shard queries and transactions get expensive (Part 16).

**Animate.** A table of accounts cut into ranges on three machines, and one range glowing hot. Keys hashed onto a ring with servers as points; adding a server takes over one arc and only those keys move. The same change under `mod N` with nearly every key moving.

**Sim.** 100,000 keys: the share of keys that move when going from 10 to 11 servers under `mod N` versus consistent hashing with virtual nodes. Assert about 91% versus about 9%. Load spread with and without virtual nodes.

**Links.** Part 7.

**Sources.** Karger and others, "Consistent Hashing and Random Trees" (STOC 1997). DeCandia and others, "Dynamo" (SOSP 2007), partitioning section. Vitess or CockroachDB docs on sharding or ranges, as a named example.

### Part 15: ds-transactions, "What does a transaction really promise?"

**Teach.** ACID: atomic (all or nothing), consistent (your rules hold), isolated (concurrent transactions don't see each other's half-done work, to some degree), durable (committed means saved). Isolation comes in levels, each allowing specific anomalies. Read committed allows a **lost update** (two read-modify-writes clobber each other). Snapshot isolation (Postgres's Repeatable Read) prevents that but allows **write skew** (two doctors both go off call because each saw the other on call). Serializable prevents both, at a cost in aborts or waiting. The default level is usually not serializable (check the docs).

**Animate.** Two transactions on two timelines reading and writing the same balance; under read committed one update vanishes. The on-call example: two doctors, each sees the other on duty, both leave. Serializable aborting one of them.

**Sim.** Simulate interleavings of the lost-update and write-skew examples under read committed, snapshot and serializable rules (toy implementations); count the bad outcomes per level and assert zero under serializable.

**Links.** The Go short on storing data safely from a service.

**Sources.** PostgreSQL docs, "Transaction Isolation" (postgresql.org/docs/current/transaction-iso.html). Berenson and others, "A Critique of ANSI SQL Isolation Levels" (SIGMOD 1995). Ports and Grittner, "Serializable Snapshot Isolation in PostgreSQL" (VLDB 2012).

### Part 16: ds-distributed-transactions, "How do you commit across two databases?"

**Teach.** Moving money from a ledger in one database to an account in another needs both changes or neither. **Two-phase commit**: a coordinator asks every participant to prepare (promise it can commit), then tells them all to commit. Its weakness: if the coordinator dies after "prepare", participants are stuck holding locks until it returns (it blocks). **Sagas** split the work into local steps, each with a compensating step (refund, release) that runs if a later step fails. Sagas never block, but others can see the in-between state. The **transactional outbox**: write the change and the message to send in one local transaction, and publish the message afterwards.

**Animate.** A coordinator and two databases: prepare, two yes votes, commit. The coordinator crashing between the phases, and the databases frozen with locks held. A saga as a row of steps, step three failing, and compensations running back along the row. An outbox table filling in the same transaction, and a relay publishing from it.

**Sim.** Two-phase commit with a coordinator crash at a random point: count blocked participants. A saga with random step failures: assert that every run ends either fully done or fully compensated.

**Links.** Parts 4 and 15.

**Sources.** Jim Gray and Leslie Lamport, "Consensus on Transaction Commit" (2006). Garcia-Molina and Salem, "Sagas" (SIGMOD 1987). microservices.io, "Saga" and "Transactional outbox" patterns (Chris Richardson). PostgreSQL docs on PREPARE TRANSACTION, as a named example.

### Part 17: ds-logs, "Why do so many systems run on a log?"

**Teach.** An append-only **log** of events in order is the simplest shared truth: writers append, readers read at their own pace and remember an **offset**. Replaying the log rebuilds any state, so a new service can be built from history. Raft (Part 13) replicates a log, a database's write-ahead log is one, and Kafka is a log as a service. Split a log into partitions to scale, and ordering then holds only within a partition, so pick the key (account, wallet address) whose order matters. Consumer groups share the partitions. Retention and compaction decide how much history stays.

**Animate.** A tape of events growing on the right; three readers at different offsets; a new reader starting at zero and catching up. The log split into four partitions by account; one account's events always landing in the same partition in order; events for different accounts interleaving.

**Sim.** Events for several accounts hashed into partitions; assert per-account order is preserved and global order isn't. Rebuild balances by replaying the log from offset zero and assert they match the live state.

**Links.** Parts 4 and 13. The Go short on fetching a million blocks, for a consumer that keeps up.

**Sources.** Jay Kreps, "The Log: What every software engineer should know about real-time data's unifying abstraction" (LinkedIn Engineering, 2013). Apache Kafka documentation, introduction and design (topics, partitions, offsets, consumer groups). PostgreSQL docs, "Write-Ahead Logging".

### Part 18: ds-backpressure, "What happens when work arrives faster than you can do it?"

**Teach.** When arrivals outrun service, a queue grows without limit and latency climbs with it. **Little's law** ties them together: average items in the system = arrival rate × average time in the system. Near full utilisation, waiting time explodes: going from 80% to 95% busy multiplies the wait several times. Three answers: **backpressure** (slow the sender with a bounded queue that blocks or refuses), **load shedding** (drop or reject the excess early, cheaply), and **circuit breakers** (stop calling a failing dependency for a while). An unbounded queue just turns an overload into an outage later.

**Animate.** A conveyor feeding a worker, boxes piling up as arrivals speed up; a latency meter climbing. A bounded queue with a gate that closes and tells the sender to wait. A shed lane where excess requests are turned away at the door. A utilisation dial and the wait-time curve shooting up past 80%.

**Sim.** A single-server queue at utilisations from 50% to 99%: measure average wait and check it against the M/M/1 formula ρ/(1 − ρ) service times. Compare an unbounded queue with a bounded queue plus shedding under a burst: tail latency and dropped share.

**Links.** Part 3 (retry storms). The Go short on worker pools, for bounded concurrency in code.

**Sources.** John D. C. Little, "A Proof for the Queuing Formula: L = λW" (1961), or a reputable summary. Google SRE book, "Handling Overload" and "Addressing Cascading Failures". AWS Builders' Library, "Using load shedding to avoid overload" and "Avoiding insurmountable queue backlogs". Martin Fowler, "CircuitBreaker" (martinfowler.com).
