# Databases and Storage series: plan (2026-12-23)

A new playlist, **Databases and Storage** (id `databases`, slug prefix `db-`), of 14 parts from beginner to advanced. It opens up the inside of a database engine: pages, B-trees, caches, logs, LSM trees, versions, locks and query plans.

**Why it matters for the target roles.** In the job tracker (`~/Coding/blockchain-ecosystem/tracker/skills-summary.md`), SQL and Postgres appear in 34 high and medium fit roles. Storage is the whole job in Anza's storage role (`prep/anza.md`: page cache, mmap, compaction, durability). It is "a core component of a node or database" in Matter Labs' node role. It is the data platform at Helius, and the ledger at Robinhood and Coinbase. A node's state database is its slowest part, so this playlist explains why.

**What already exists, and must not be retaught:**
- `sd-databases`: which database to pick, and that an index turns a scan into a jump.
- `sd-node-storage`: versioned state, pruning, trie versus flat copy, snapshots.
- `ds-transactions`: what isolation levels promise.
- `ds-logs`: a log as a shared truth.
- `ds-replication`: copying a database to other machines.
- `bc-state-root`: the state trie.
- `go-postgres` and `sd-ledger`: using a database safely, and ledger design.

This playlist is the layer underneath them: how the engine keeps those promises. Point to those shorts by topic.

## Series rules

These are the same as the Distributed Systems plan (`docs/distributed-systems-shorts-plan.md`), with these changes:

- **One idea per part, built from earlier parts.** Name the earlier part in one sentence; later parts only as "a later part".
- **General idea first, blockchain case second.** Open with the idea on a plain table (Alice's and Bob's accounts), then switch to the blockchain worked example, which carries the walk and the sim. The recap states the general idea.
- **Shared cast and props.** Alice and Bob are users. The running table is `accounts` (id, owner, balance) and, for indexer cases, `transfers` (block, tx_hash, from, to, amount). Disk is drawn as a shelf of numbered pages; memory as a desk.
- **Conceptual, not a tool course.** Postgres, SQLite, RocksDB, Pebble and MDBX appear only as named examples. No configuration flags, no SQL tutorials.
- **Claims about real engines need a fetched source.** Examples are which client uses which store, page sizes, default settings, and how Postgres stores row versions. Use the engine's own docs or source, or the original paper. Version-dependent facts need "at the time of writing" or no number.
- **Numbers come from sims** that `scripts/lang/check.py` runs: toy B-trees, toy LSM trees, toy buffer pools, Bloom filter false-positive rates.
- **Interview focus without an interview line.** Tags: `[databases, interviews, blockchain]`. `draft: false`.

## Final order and dates

**Dates:** three a day after Distributed Systems, which ends 2026-12-29: 2026-12-30 06:00 to 2027-01-03 12:00 UTC (times 06:00, 12:00, 18:00).

| Part | Slug | Title | Blockchain worked example | Date (UTC) | Music |
|---|---|---|---|---|---|
| 1 | db-pages | How does a database lay out rows on disk? | An indexer's transfers table on disk | 12-30 06:00 | acoustic |
| 2 | db-btree | How does a B-tree find one row in a billion? | Looking up a transaction by hash | 12-30 12:00 | chillhop |
| 3 | db-buffer-pool | Why does a database keep its own cache? | A node that slows down after a restart | 12-30 18:00 | deep-house |
| 4 | db-wal | How does a database survive a power cut? | An exchange crediting a deposit when the power fails | 12-31 06:00 | focus |
| 5 | db-crash-recovery | What does saved really mean? | A node that loses its last blocks after a crash | 12-31 12:00 | lofi-house |
| 6 | db-lsm | How does an LSM tree make writes fast? | A node writing state for every block | 12-31 18:00 | marimba |
| 7 | db-compaction | Why does an LSM tree keep rewriting its own data? | A syncing node whose disk never rests | 01-01 06:00 | space-star-sequencer |
| 8 | db-bloom-filters | How do you skip files without opening them? | The logs Bloom filter in every Ethereum block header | 01-01 12:00 | zen-lullaby-gears |
| 9 | db-btree-vs-lsm | B-tree or LSM tree: which should a node use? | MDBX in reth and Erigon versus Pebble in Geth | 01-01 18:00 | acoustic |
| 10 | db-mvcc | How do readers and writers stay out of each other's way? | An indexer serving reads while it ingests blocks | 01-02 06:00 | chillhop |
| 11 | db-locks | Why can two transactions wait on each other forever? | Two transfers between the same two accounts | 01-02 12:00 | deep-house |
| 12 | db-index-design | Which index does a query need? | "All transfers for this address, newest first" | 01-02 18:00 | focus |
| 13 | db-query-planner | How does a database decide how to run a query? | Joining transfers to token prices | 01-03 06:00 | lofi-house |
| 14 | db-columnar | Why do analytics databases store columns? | Summing a year of stablecoin transfers | 01-03 12:00 | marimba |

### Part 1: db-pages, "How does a database lay out rows on disk?"

**Teach.** Disks and SSDs read and write in blocks, not bytes, so a database stores rows in fixed-size **pages** and reads a whole page at a time. A slotted page has a header, a slot array pointing to rows, and free space in the middle. Reading one row costs a whole page, so rows that are read together should sit together. A table without an index is a heap of pages, and finding one row means reading them all.

**Blockchain case.** An indexer stores every transfer in a `transfers` table. Looking up one transaction with no index reads every page. Adding a row fills a page, and the next row starts a new one. Rows from one block land next to each other because they are inserted together. That is why "all transfers in block N" is fast, and "all transfers for Alice" is not.

**Animate.** A shelf of numbered pages. One page opens to show the header, the slot array growing from the front and rows growing from the back. A full scan lighting every page in turn to find one hash. Rows from block 100 clustering in one page; Alice's rows scattered across twenty.

**Sim.** A toy heap file with a fixed page size: count pages read for a block lookup versus an address lookup over random transfers. Assert the block lookup reads far fewer pages.

**Links.** The System Design short on choosing a database. The Blockchain short on the life of a transaction.

**Sources.** The PostgreSQL docs, "Database Page Layout". The SQLite file format docs. Petrov, *Database Internals* (O'Reilly, 2019), the chapter on file formats.

### Part 2: db-btree, "How does a B-tree find one row in a billion?"

**Teach.** A **B-tree** (in practice a B+tree) keeps keys sorted in pages. Inner pages hold keys and child pointers; leaf pages hold the entries. One page holds hundreds of keys (the **fan-out**), so the tree stays shallow: three or four levels reach billions of rows. Lookups walk from the root down. An insert into a full page **splits** it in two and pushes a key up. Leaves are linked, so a range scan walks sideways.

**Blockchain case.** The indexer adds an index on `tx_hash`. Finding one transaction is now a walk of three or four pages instead of a full scan. Hashes are random, so inserts land on random leaves all over the tree, which is the seed of Part 9's question.

**Animate.** A three-level tree with a hash walking down from the root, one page per level lighting up. A leaf filling up and splitting, a key rising to the parent. A range scan sliding along linked leaves. A counter comparing pages read: full scan versus tree.

**Sim.** A toy B+tree with a small fan-out: insert random hashes, assert the height grows as log base fan-out of n, and that every lookup finds its key. Report the height at a realistic fan-out for a billion keys.

**Links.** Part 1. The System Design short on choosing a database (indexes as a jump). The Go short on Postgres.

**Sources.** Bayer and McCreight, "Organization and Maintenance of Large Ordered Indexes" (1972). Petrov, *Database Internals*, B-tree chapters. PostgreSQL docs, "B-Tree Indexes".

### Part 3: db-buffer-pool, "Why does a database keep its own cache?"

**Teach.** Memory is far faster than disk, so a database keeps hot pages in a **buffer pool** on its desk. A read that hits the pool is cheap; a miss reads from disk and evicts some other page, usually the least recently used. Changed pages are **dirty** and must be written back before eviction. The operating system has its own page cache too, so some databases cache twice and others lean on the OS (a later playlist on Linux explains the OS side). The hit ratio decides speed.

**Blockchain case.** A node restarts and its cache is empty. Every state read for the first blocks misses and goes to disk, so block processing crawls until the hot accounts are cached again. Popular contracts stay hot; a random old account is almost always a miss.

**Animate.** A desk with eight page slots and a shelf of hundreds. Reads landing on the desk (green) or fetched from the shelf (amber). An old page leaving the desk; a dirty page written back first. A hit-ratio meter climbing after a restart while block times fall.

**Sim.** A toy LRU buffer pool fed a skewed access pattern (a few hot accounts, many cold): hit ratio by pool size, and cold start versus warm. Assert the hit ratio rises with pool size and that a cold start is slower.

**Links.** Parts 1 and 2. The System Design short on caching. The System Design short on node storage.

**Sources.** PostgreSQL docs on `shared_buffers` and the OS cache, as a named example. Petrov, *Database Internals*, buffer management. Pebble or MDBX docs on caching, whichever is named.

### Part 4: db-wal, "How does a database survive a power cut?"

**Teach.** Writing changed pages straight to their place is slow, and a crash in the middle leaves a page half-written. Instead, a database first appends the change to a **write-ahead log** (WAL) and forces it to disk. Only then does it say "committed". The pages can be written later. The log is sequential, so it is fast. Many commits can share one flush (**group commit**). The rule: log first, pages later.

**Blockchain case.** An exchange credits Alice's deposit: one row in the ledger, one in her balance. The power fails halfway. Without a WAL, one row may be on disk and the other not. With a WAL, the commit is either fully in the log or not at all, so the ledger stays balanced. A node uses the same trick when it saves a block's state changes.

**Animate.** Alice's credit as two page updates and the power cutting between them, leaving one page changed. The same scene with a log: the entry appended, a flush, "committed", and the pages updated lazily. Several commits waiting at the log and going down in one flush.

**Sim.** A toy store that crashes at a random step, with and without a WAL. Assert that the WAL version never leaves a half-applied transfer in 10,000 random crashes, and the no-WAL version sometimes does.

**Links.** The Distributed Systems shorts on logs and on transactions. The System Design short on ledgers.

**Sources.** PostgreSQL docs, "Write-Ahead Logging (WAL)" and "WAL Configuration". SQLite docs, "Write-Ahead Logging". Mohan et al., "ARIES" (ACM TODS, 1992).

### Part 5: db-crash-recovery, "What does saved really mean?"

**Teach.** After a crash, the database replays the WAL from the last **checkpoint** to rebuild the pages, so committed work comes back. Checkpoints bound how far back replay starts. Saved means flushed: a write sits in memory buffers until `fsync` forces it to the device. Skip the flush (or let a disk cache lie about it) and a commit you already acknowledged can vanish. Most databases let you trade durability for speed, so "saved" is a setting. If a flush fails, retrying it is not safe.

**Blockchain case.** A node acknowledges a block, then crashes before its writes are flushed. On restart it is a few blocks behind what it reported and must re-execute them. That is fine for a node, because the chain has the blocks. It is not fine for an exchange that already told Alice her withdrawal was recorded. Pick durability per use: relaxed for a rebuildable cache, strict for a ledger.

**Animate.** A write travelling from the app to a buffer, to the OS, to the disk cache, to the platter, with "saved?" asked at each stop. A crash and a replay from the checkpoint mark filling the pages back in. A node's head jumping back three blocks after a crash, then catching up.

**Sim.** A toy WAL with checkpoints: crash at random points and assert recovery restores exactly the committed transactions. Count replay length versus checkpoint interval.

**Links.** Part 4. The Distributed Systems short on retries (why a failed flush is not "try again").

**Sources.** PostgreSQL docs, "Reliability" and "WAL Internals". The PostgreSQL fsync mailing-list discussion of 2018 and the PostgreSQL 12 release notes on fsync failures (fetch; don't quote from memory). Linux `fsync(2)` man page.

### Part 6: db-lsm, "How does an LSM tree make writes fast?"

**Teach.** A **log-structured merge tree** never updates in place. Writes go to a sorted table in memory (the **memtable**) and to a log for safety. When the memtable fills, it is written out as an immutable sorted file (an **SSTable**). Writes are fast because disk writes are always sequential. Reads pay instead: a key may be in the memtable or any file, so a read checks newest first. A delete is a marker, called a **tombstone**.

**Blockchain case.** Every block changes thousands of state entries. In an LSM store those writes land in memory and go to disk as one sorted file, never seeking to old pages. Reading an account may check several files before finding its newest value.

**Animate.** Writes filling a memtable, which flips into a new file on disk. A stack of files, newest on top. A read for Alice's balance checking the memtable, then file after file, until it finds her latest value. A delete as a tombstone hiding an older value below it.

**Sim.** A toy LSM tree: random writes and reads. Count files touched per read as files pile up, and assert reads always return the newest value, tombstones included.

**Links.** Parts 2 and 4. The System Design short on node storage.

**Sources.** O'Neil et al., "The Log-Structured Merge-Tree (LSM-Tree)" (Acta Informatica, 1996). RocksDB wiki, "RocksDB Overview". Pebble docs (github.com/cockroachdb/pebble).

### Part 7: db-compaction, "Why does an LSM tree keep rewriting its own data?"

**Teach.** Files pile up, and reads slow down. **Compaction** merges files in the background: it keeps the newest value of each key and drops overwritten values and tombstones. Leveled compaction keeps each level sorted and non-overlapping, which is good for reads but rewrites data many times. Tiered compaction rewrites less but leaves more files to read. **Write amplification** is bytes written to disk per byte the app wrote. When compaction falls behind, the engine slows or stalls writes.

**Blockchain case.** A node syncing from scratch writes state far faster than at the tip, so compaction runs nonstop. The disk writes many times more than the state actually grew, which wears SSDs and is why node docs ask for fast disks. A stall shows up as block import pausing for seconds.

**Animate.** Files cascading down levels and merging, crossed-out old values falling away. A meter showing app bytes versus disk bytes, the gap widening. A write queue backing up when compaction can't keep pace, and a "stall" sign.

**Sim.** A toy leveled compactor: measure write amplification for random updates over many rounds, and file count per read with and without compaction. Assert compaction keeps only the newest value per key.

**Links.** Part 6. The Distributed Systems short on backpressure (a stall is backpressure).

**Sources.** RocksDB wiki, "Leveled Compaction", "Universal Compaction" and "Write Stalls". Pebble docs on compaction. Geth or Erigon hardware requirements pages, for the disk claim (fetch).

### Part 8: db-bloom-filters, "How do you skip files without opening them?"

**Teach.** A **Bloom filter** is a small bit array that answers "definitely not here" or "maybe here". Adding a key sets a few bits chosen by hashes; checking a key tests those bits. It never says no to a key that is present, but it sometimes says maybe to one that isn't (a **false positive**). More bits per key means fewer false positives. LSM trees keep one per file, so a read skips most files without touching disk.

**Blockchain case.** Every Ethereum block header carries a **logs Bloom filter** of the addresses and topics in its logs. A wallet looking for Alice's token transfers checks each header's filter and only opens blocks that say maybe. Some say maybe and contain nothing, which is the false-positive cost.

**Animate.** A row of bits; three hashes setting three bits for "Alice". A check for "Bob" hitting one zero bit: definitely not. A check for "Carol" landing on bits that happen to be set: maybe, then nothing in the block. A run of block headers, most skipped, a few opened.

**Sim.** A Bloom filter of chosen size and hash count: measure the false-positive rate for several bits-per-key values and compare with the standard formula. Use the real header filter size from the spec.

**Links.** Parts 6 and 7. The Blockchain short on hash functions. The System Design short on block indexers.

**Sources.** Bloom, "Space/Time Trade-offs in Hash Coding with Allowable Errors" (CACM, 1970). Ethereum Yellow Paper (logs Bloom in the block header). RocksDB wiki, "RocksDB Bloom Filter".

### Part 9: db-btree-vs-lsm, "B-tree or LSM tree: which should a node use?"

**Teach.** No engine wins at reads, writes and space all at once (the **RUM** trade-off: read, update, memory). B-trees read fast and update in place, but random writes cost seeks and page rewrites. LSM trees write fast and compress well, but reads check several files and compaction rewrites data. Key order matters for both: random keys spread writes across the whole store.

**Blockchain case.** Ethereum state keys are hashes, so they are random by design and every block touches pages all over the store. Clients chose differently, and mix stores (check each client's source at the time of writing): Geth defaults to Pebble, an LSM tree (its code, not its stale docs page); Erigon keeps recent data in MDBX, a copy-on-write B+tree, and older data in immutable files; reth keeps state in MDBX but by default sends history indexes and transaction-hash lookups to RocksDB.

**Animate.** A triangle with read, write and space at the corners; B-tree and LSM tree pulling toward different corners. Hashed keys scattering writes across a B-tree's leaves; the same writes landing in one sorted LSM file. Two client logos (text labels) under their store.

**Sim.** Toy B-tree and toy LSM tree fed the same random-key workload: pages written per update and pages read per lookup. Assert B-tree reads are cheaper and LSM writes are cheaper.

**Links.** Parts 2, 6 and 7. The System Design short on node storage. The Blockchain short on the state root.

**Sources.** Athanassoulis et al., "Designing Access Methods: The RUM Conjecture" (EDBT, 2016). reth book and Erigon docs (database). Geth docs (database, Pebble). libmdbx README.

### Part 10: db-mvcc, "How do readers and writers stay out of each other's way?"

**Teach.** The Distributed Systems short on transactions showed what snapshot isolation promises. **MVCC** is how it is built. An update writes a new version of the row and leaves the old one, each version tagged with the transaction that made it. A reader sees only versions committed before its snapshot, so readers never block writers. Old versions pile up until garbage collection removes them (Postgres calls it vacuum). One long-running reader keeps old versions alive and the table bloats.

**Blockchain case.** An indexer ingests every block while its API serves reads. With MVCC, a read sees a consistent block range even while the next block's rows are being written. A forgotten analytics query left open for hours keeps every old version alive, and the transfers table doubles in size.

**Animate.** Alice's row with versions stacked behind it, each labelled with a transaction number. Two readers with different snapshots seeing different versions of the same row. A long-running reader pinning a growing pile of dead versions; it ends, and the pile is swept.

**Sim.** A toy MVCC store with transaction ids and snapshots: assert every reader sees a consistent state while writers commit. Count dead versions with and without a long-running reader.

**Links.** The Distributed Systems short on transactions. Part 5.

**Sources.** PostgreSQL docs, "Concurrency Control" (MVCC intro) and "Routine Vacuuming". Bernstein and Goodman, "Multiversion Concurrency Control: Theory and Algorithms" (ACM TODS, 1983).

### Part 11: db-locks, "Why can two transactions wait on each other forever?"

**Teach.** When two writers touch the same row, one must wait: a **row lock**. If transaction A holds row 1 and wants row 2 while B holds row 2 and wants row 1, both wait forever: a **deadlock**. Databases detect the cycle and abort one transaction, which must retry. The fix in code is to always lock rows in the same order. `SELECT ... FOR UPDATE` takes the lock at read time, so a check-then-write can't race.

**Blockchain case.** An exchange moves funds between two internal accounts. Transfer 1 goes from A to B, and transfer 2 from B to A, at the same moment. Each locks its source first, and they deadlock. Locking the lower account id first removes the cycle. The same shape appears in Solana, where a transaction lists its accounts up front so the runtime can lock them (the Blockchain short on Solana).

**Animate.** Two transactions as arrows grabbing rows, each holding one and reaching for the other, a red cycle drawn. The database cutting one arrow and it retrying. The same transfers locking in id order and passing through one after the other.

**Sim.** Random concurrent transfers over a few accounts with a toy lock manager: count deadlocks when locking source first, and assert zero when locking in id order.

**Links.** Part 10. The Distributed Systems short on transactions. The Blockchain short on Solana.

**Sources.** PostgreSQL docs, "Explicit Locking" (row locks and deadlocks). Gray et al., "Granularity of Locks and Degrees of Consistency" (1976), or a reputable summary.

### Part 12: db-index-design, "Which index does a query need?"

**Teach.** An index helps only if its column order matches the query. A **composite index** on (a, b) serves "a = ?" and "a = ? order by b", but not "b = ?" alone. A **covering index** holds every column the query needs, so the table is never touched. **Selectivity** matters: an index on a column with two values rarely helps. Every index slows writes (the System Design short on choosing a database), so add the ones your queries prove they need.

**Blockchain case.** The indexer's hot query is "all transfers for this address, newest first". An index on `block` alone scans everything. An index on (`to`, `block`) jumps to Alice's rows already in order. Adding `amount` makes it covering. A second query, by `from`, needs its own index, and each one adds cost to every block's inserts.

**Animate.** The query as a card; three candidate indexes as sorted lists. The wrong one forcing a scan, the right one jumping to Alice's slice already sorted by block. A write meter ticking up with every extra index.

**Sim.** A toy table with sorted-list indexes: count rows touched for the query under each index choice, and inserts cost per index. Assert the (`to`, `block`) index touches only Alice's rows.

**Links.** Part 2. The System Design shorts on choosing a database and block indexers.

**Sources.** Markus Winand, *Use The Index, Luke* (use-the-index-luke.com): concatenated indexes, index-only scans. PostgreSQL docs, "Multicolumn Indexes" and "Index-Only Scans".

### Part 13: db-query-planner, "How does a database decide how to run a query?"

**Teach.** SQL says what you want, not how. The **planner** builds candidate plans (which index, which join order, which join method) and picks the cheapest by estimated cost. Estimates come from **statistics** about the data: row counts and value spread. Join methods differ: nested loop for small inputs, hash join for large unsorted ones, merge join for sorted ones. Stale statistics give a confident, wrong plan. `EXPLAIN` shows the plan chosen.

**Blockchain case.** The indexer joins transfers to a token price table to value Alice's history. With fresh stats, the planner finds Alice's few rows by index and looks up each price (nested loop). After a big backfill, the stats still say the table is small, and the planner picks a plan that scans everything. Refreshing the stats fixes it with no code change.

**Animate.** A query card fanning out into three plan trees, each with a cost tag; the cheapest lighting up. A nested loop and a hash join side by side on small and large inputs. A stats card marked "stale" pointing the planner at the slow plan.

**Sim.** A toy cost model over two join methods: choose by estimated row counts and compare with true cost. Assert that wrong estimates flip the choice to a slower plan.

**Links.** Part 12. The System Design short on observability (finding the slow step).

**Sources.** PostgreSQL docs, "Using EXPLAIN" and "Statistics Used by the Planner". Selinger et al., "Access Path Selection in a Relational Database Management System" (SIGMOD, 1979).

### Part 14: db-columnar, "Why do analytics databases store columns?"

**Teach.** Row stores keep each row together, which is right for "fetch Alice's account". Analytics asks "sum one column over a billion rows", and a row store reads every column to get one. **Column stores** keep each column in its own file, so a sum reads only that column. Values in one column look alike, so they compress well. Engines scan many values per instruction. Updates are costly, so column stores suit append-only history. Many teams run both kinds: a row store for live work and a column store for analysis.

**Blockchain case.** "Total stablecoin volume per day for a year" touches every transfer, but needs only `block`, `token` and `amount`. In a row store it reads every column of every row. In a column store it reads three columns, compressed. Chain analytics and data platforms copy chain data into column stores for this reason.

**Animate.** The transfers table split into row pages, then into column strips. A sum query lighting every row page versus three column strips. The `token` column compressing into runs. Two databases side by side: live ledger (rows), analytics (columns), fed by the same log.

**Sim.** A toy table stored both ways: bytes read for a sum query, and compressed size of a repetitive column with run-length encoding. Assert the column layout reads less.

**Links.** Parts 1 and 13. The Distributed Systems short on logs. The System Design short on chain streaming.

**Sources.** Stonebraker et al., "C-Store: A Column-oriented DBMS" (VLDB, 2005). Apache Parquet docs (file format). DuckDB or ClickHouse docs, as a named example of a column store (fetch).
