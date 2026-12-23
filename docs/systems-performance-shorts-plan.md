# Linux and Performance series: plan (2026-12-23)

A new playlist, **Linux and Performance** (id `systems-performance`, slug prefix `os-`), of 12 parts. It covers what the operating system does under a running service, and where time and memory go.

**Why it matters for the target roles.** In the job tracker, Linux, Kubernetes and Docker add up to about 58 mentions. The prep notes ask for specific things:
- Coinbase's node role: profiling production infrastructure.
- Jump's systems intern role: Linux internals.
- Helius: debugging latency-sensitive, high-throughput services.
- Anza: page cache, mmap and direct I/O.

**It must not become a command tour.** Every part is a "why" question with an idea behind it. Tools such as `perf`, `strace`, `top` and `kubectl` appear at most as one named example, never as a walkthrough.

**What already exists, and must not be retaught:**
- `go-performance`: pprof, allocation, GOGC and GOMEMLIMIT.
- `sd-observability`: metrics, logs, traces, p99 and fan-out.
- `ds-backpressure`: queues and utilisation.
- `rust-async` and `rust-tokio`: async tasks.
- the Go goroutine shorts.
- `sd-node-p2p`: peer networking.

Point to them by topic. This playlist sits underneath them: what the kernel does.

## Series rules

These are the same as the Distributed Systems plan (`docs/distributed-systems-shorts-plan.md`), with these changes:

- **One idea per part, built from earlier parts.** General idea first, blockchain case second.
- **Shared cast and props.** The service is a blockchain node (N1) or an RPC gateway. The kernel is drawn as a desk clerk between programs and hardware; the CPU as a few workers; memory as a desk; disk as a shelf. Users are Alice and Bob.
- **Claims about the kernel or runtimes need a fetched source:** man pages, kernel docs, Kubernetes docs, Go or tokio docs. Numbers that depend on hardware (latencies, context-switch cost) come from a sim or a cited table, labelled as rough.
- **Sims are toy models** run by `scripts/lang/check.py`: an LRU page cache, a round-robin scheduler, a toy event loop, a CFS-quota throttle, a sampling profiler over a fake call stack. Where a real measurement helps (a cache-line scan), save a one-off run and label it.
- **Interview focus without an interview line.** Tags: `[linux, performance, interviews, blockchain]`. `draft: false`.

## Final order and dates

**Dates:** three a day after Databases and Storage, which ends 2027-01-03 12:00: 2027-01-03 18:00 to 2027-01-07 12:00 UTC.

| Part | Slug | Title | Blockchain worked example | Date (UTC) | Music |
|---|---|---|---|---|---|
| 1 | os-processes | What happens when you run a program? | Starting a node: process, threads, system calls | 01-03 18:00 | space-star-sequencer |
| 2 | os-virtual-memory | Why does every program think it owns all the memory? | A node whose memory use looks like eight terabytes | 01-04 06:00 | zen-lullaby-gears |
| 3 | os-page-cache | Why is the second read so much faster? | A node restart, and "free" memory that is really cache | 01-04 12:00 | acoustic |
| 4 | os-file-descriptors | Why does a server run out of files? | A node with thousands of peers and RPC clients | 01-04 18:00 | chillhop |
| 5 | os-event-loops | How does one thread serve ten thousand connections? | An RPC gateway holding ten thousand subscriptions | 01-05 06:00 | deep-house |
| 6 | os-threads | Why can more threads make a server slower? | Verifying a block's signatures on many cores | 01-05 12:00 | focus |
| 7 | os-cpu-caches | Why does the same work run faster in a different order? | Scanning accounts in key order versus hash order | 01-05 18:00 | lofi-house |
| 8 | os-memory-pressure | What happens when memory runs out? | A node killed by the OOM killer during sync | 01-06 06:00 | marimba |
| 9 | os-tcp | Why is a new connection slow? | An RPC client that opens a connection per call | 01-06 12:00 | space-star-sequencer |
| 10 | os-containers | What is a container, really? | A validator in Kubernetes, throttled by its CPU limit | 01-06 18:00 | zen-lullaby-gears |
| 11 | os-latency-spikes | Where do latency spikes come from? | A validator that misses its attestation deadline | 01-07 06:00 | acoustic |
| 12 | os-profiling | How do you find where the time goes? | A node whose block import got slower | 01-07 12:00 | chillhop |

### Part 1: os-processes, "What happens when you run a program?"

**Teach.** A **process** is a running program with its own memory, open files and one or more **threads**. Programs can't touch hardware directly; they ask the kernel with a **system call** (read a file, open a socket, get the time). A system call crosses from user mode into kernel mode and back, which costs far more than a function call. The kernel schedules threads onto CPU cores and switches between them.

**Blockchain case.** Starting a node creates one process with many threads: peer networking, block import, RPC, the database. Every peer message read, every state read from disk and every RPC response is a system call. Batching work (reading many bytes per call) is why a node can handle thousands of messages a second.

**Animate.** A program box asking the kernel clerk for a file across a counter; the trip shown as a round trip with a time cost. A node process opening up into labelled threads. Many tiny reads versus one big read: count the trips to the counter.

**Sim.** A toy cost model: total time for reading N bytes in chunks of different sizes, with a fixed per-call cost. Assert bigger chunks need fewer calls and less time. Optionally, a saved one-off measurement of a real read loop, labelled.

**Links.** The Blockchain short on what a node does.

**Sources.** Linux man pages `syscalls(2)`, `fork(2)`, `execve(2)`, `pthreads(7)`. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces* (free online), chapters on processes and limited direct execution.

### Part 2: os-virtual-memory, "Why does every program think it owns all the memory?"

**Teach.** Each process sees its own **virtual address space**; the kernel maps virtual pages to physical memory with page tables. A page is mapped to real memory only when it is first touched, which is a **page fault**. Virtual size can therefore be huge while resident size (RSS) is small. `mmap` maps a file into memory: reading the memory reads the file, and the kernel loads pages on demand.

**Blockchain case.** reth keeps its state in MDBX (the Databases short comparing B-trees and LSM trees); at the time of writing its source sets an 8 TB size limit and MDBX maps that whole range at once. (Erigon's MDBX file stays near 25 GB, so it is not the example.) Its virtual size reads over eight terabytes, and new operators panic. The number that matters is resident memory, plus how much of the file the page cache holds (Part 3).

**Animate.** Two processes, each with its own tidy address space, mapped onto one scattered physical memory. A touch on an unmapped page triggering a fault and a page being filled in. A one-terabyte mapped file with only a few pages lit as resident; a "VIRT 1 TB, RES 8 GB" readout.

**Sim.** A toy page table with demand paging: touch a random subset of a large mapping, count faults and resident pages. Assert resident is far below virtual.

**Links.** Part 1. The Databases shorts on the buffer pool and on B-trees versus LSM trees.

**Sources.** *Operating Systems: Three Easy Pieces*, chapters on address spaces and paging. Linux man page `mmap(2)`. libmdbx README (memory mapping).

### Part 3: os-page-cache, "Why is the second read so much faster?"

**Teach.** The kernel keeps recently read file pages in spare memory, the **page cache**. The second read of the same data comes from memory. Writes usually land in the cache as **dirty** pages and reach disk later (writeback), unless the program calls `fsync`. "Free" memory on a busy server is mostly cache, and that is good. The kernel gives it back when programs need it.

**Blockchain case.** A node restarted on the same machine is fast quickly, because its database pages are still in the page cache. After a reboot the cache is empty, and the first hour is slow. A monitoring dashboard showing "95% memory used" on a node host is mostly cache, not a leak.

**Animate.** A read going to the shelf the first time and to the desk the second time. A memory bar split into programs, cache and free, the cache part growing as the node reads. A program asking for memory and the cache shrinking to make room. Dirty pages trickling to disk.

**Sim.** A toy LRU page cache over a skewed read pattern: hit ratio by cache size, and cold versus warm start. Assert warm start reads far less from disk.

**Links.** Part 2. The Databases shorts on the buffer pool and on what saved really means.

**Sources.** Linux kernel docs (admin guide) on memory and writeback (fetch the relevant page). Linux man page `fsync(2)`. Brendan Gregg, *Systems Performance* (2nd ed., 2020), file system chapter.

### Part 4: os-file-descriptors, "Why does a server run out of files?"

**Teach.** Every open file, socket and pipe is a **file descriptor**, a small number the process uses to refer to it. Each process has a limit. A server with many connections, or one that forgets to close them, hits the limit and gets "too many open files", so new connections fail while old ones keep working. Connections that are closed but not yet gone (TIME_WAIT) also take resources.

**Blockchain case.** A node holds sockets for every peer, every RPC client and every open database file. Raise peers and RPC traffic, and it hits the default limit, so new peers can't connect and RPC calls fail at random. An RPC client that opens a connection per call and never closes it leaks descriptors until the node refuses everyone.

**Animate.** A process with a numbered drawer of descriptors filling up: files, peer sockets, RPC sockets. The drawer full and a new peer bouncing off. A leaking client adding a descriptor per call that never comes back.

**Sim.** A toy server with a descriptor limit and a leaky client: count accepted connections over time and assert it hits the limit. The same with closing: assert it never does.

**Links.** Part 1. The Go short on stopping code on time (closing resources). The System Design short on RPC gateways.

**Sources.** Linux man pages `open(2)`, `getrlimit(2)`, `socket(7)`. Geth or another client's docs on the open-files limit, if one documents it (fetch).

### Part 5: os-event-loops, "How does one thread serve ten thousand connections?"

**Teach.** A blocking read makes a thread wait. One thread per connection works until the threads themselves cost too much. Instead, sockets are set to non-blocking, and one call asks the kernel "which of these ten thousand are ready?". On Linux that is **epoll**. An **event loop** handles only the ready ones, then asks again. Goroutines and tokio tasks are built on this: you write blocking-style code, and the runtime turns it into an event loop.

**Blockchain case.** An RPC gateway keeps ten thousand websocket subscriptions open for new blocks, but only a few send anything at once. With one thread each, it needs ten thousand threads. With an event loop, a few threads wait on epoll and wake only for the sockets that have data. When a block arrives, the loop pushes it out to every subscriber.

**Animate.** Ten thousand phones, each with its own waiter standing idle; then one waiter watching a board that lights up only the phones that ring. The Go and Rust shorts' tasks shown as tickets on the same board.

**Sim.** A toy event loop over simulated sockets with random readiness: assert every message is handled, and compare thread count and idle time against thread-per-connection.

**Links.** Part 4. The Rust shorts on async and tokio. The Go short on goroutines and channels. The System Design short on chain streaming.

**Sources.** Linux man pages `epoll(7)` and `select(2)`. Dan Kegel, "The C10K problem". Go runtime netpoller or tokio docs (I/O driver), as named examples.

### Part 6: os-threads, "Why can more threads make a server slower?"

**Teach.** A core runs one thread at a time. Extra threads take turns, and each switch (a **context switch**) saves and restores state and cools the CPU caches. CPU-bound work gains little beyond one thread per core; past that, switches and lock contention eat the gain. Waiting-bound work (network, disk) can use many more. Size worker pools by what the work waits on.

**Blockchain case.** Checking a block's signatures is CPU work that splits cleanly, so a node spreads it across cores. Going from one thread to the core count speeds it up nearly linearly. Going to ten times the core count makes it slower, because threads fight for cores and for the shared queue lock.

**Animate.** Four cores and a pile of signatures. Four threads sharing it smoothly; forty threads jostling, with switch marks between each slice. A speed-up curve rising to the core count, then bending down.

**Sim.** A toy scheduler with a fixed switch cost and a shared-lock penalty: throughput by thread count for CPU-bound and wait-bound work. Assert CPU-bound work peaks near the core count and wait-bound work keeps gaining.

**Links.** Part 5. The Go short on worker pools. The Rust short on threads. The Blockchain short on BLS (fewer signatures to check).

**Sources.** *Operating Systems: Three Easy Pieces*, scheduling and concurrency chapters. Linux man page `sched(7)`. Brendan Gregg, *Systems Performance*, CPU chapter.

### Part 7: os-cpu-caches, "Why does the same work run faster in a different order?"

**Teach.** Main memory is slow next to the CPU, so the CPU keeps small, fast **caches**. Memory moves in **cache lines** (commonly 64 bytes). Reading data in order uses every byte of each line and lets the CPU prefetch the next one; jumping around wastes most of each line. Two threads writing different variables in the same line fight over it (**false sharing**). The same algorithm can run several times faster just by changing its memory layout.

**Blockchain case.** Summing balances over accounts stored in an array, in order, is fast. Following hashed keys through a map visits memory at random, so it is several times slower for the same work. That is the in-memory version of the Databases short on why hashed state keys hurt.

**Animate.** Memory as a long row of boxes grouped into lines. A sequential scan sweeping line after line with a prefetch arrow running ahead. A random walk hopping between lines, each hop a miss. Two threads' counters sharing one line and the line bouncing between cores.

**Sim.** A toy cache model (lines, a small LRU cache) counting misses for sequential versus random access. Optionally, a saved one-off timing of a real array scan both ways, labelled with the machine.

**Links.** Part 6. The Databases short on B-trees versus LSM trees. The Go short on performance.

**Sources.** Ulrich Drepper, "What Every Programmer Should Know About Memory" (2007). Intel or AMD optimization manual section on cache lines (fetch for the line size claim).

### Part 8: os-memory-pressure, "What happens when memory runs out?"

**Teach.** When memory runs low, the kernel first drops page cache, then may swap memory to disk, which makes everything crawl. If that isn't enough, the **OOM killer** picks a process and kills it, usually the biggest. A container or cgroup memory limit triggers the same kill inside the limit, even if the machine has memory free. Garbage-collected runtimes need to know the limit, or they grow past it.

**Blockchain case.** A node syncing from scratch grows its caches until the host runs out, and the kernel kills it mid-sync. It restarts, re-reads and gets killed again. Setting the node's cache size, or the Go runtime's memory limit (the Go short on performance), below the container limit keeps it alive.

**Animate.** A memory bar filling: cache shrinking first, swap spilling to disk, then a red OOM marker and the node process vanishing. The node restarting and climbing again. The same run with a soft limit: the garbage collector working harder near the ceiling, and the process staying under it.

**Sim.** A toy memory model with cache, a growing heap, swap and a hard limit: assert the process is killed without a soft limit and survives with one, and log time spent in swap.

**Links.** Parts 2 and 3. The Go short on performance (memory limit).

**Sources.** Linux kernel docs on the OOM killer and cgroup v2 memory controller (fetch). Go docs, "A Guide to the Go Garbage Collector" (memory limit).

### Part 9: os-tcp, "Why is a new connection slow?"

**Teach.** A TCP connection starts with a handshake, one round trip, and TLS adds more (the Web Security short on TLS). The sender then starts slow and grows its sending window as data gets through (**slow start**), so a fresh connection can't use the full link at once. Small writes can wait on each other (Nagle's algorithm and delayed ACKs). One lost packet stalls everything behind it on that connection (**head-of-line blocking**). Reusing connections (**keep-alive**, pools) skips all of this.

**Blockchain case.** A wallet backend calls an RPC provider in another region, opening a new HTTPS connection for every call. Each call pays handshakes before any data moves, so a 2 ms query takes the time of several round trips. A connection pool makes the same calls cost one round trip each.

**Animate.** A handshake as arrows crossing an ocean, then TLS arrows, then finally the request. A window widening packet by packet in slow start. A lost packet holding up a queue behind it. Side by side: new connection per call versus one pooled connection, with a total-time counter.

**Sim.** A toy round-trip model: total time for N calls with a new connection each versus a pooled one, at a given round-trip time. Assert pooling saves about the handshake cost per call.

**Links.** Part 4. The Web Security short on TLS. The Go short on JSON-RPC. The System Design short on RPC gateways.

**Sources.** RFC 9293 (TCP), RFC 5681 (congestion control), RFC 8446 (TLS 1.3 handshake). Ilya Grigorik, *High Performance Browser Networking* (free online), TCP chapter.

### Part 10: os-containers, "What is a container, really?"

**Teach.** A container is an ordinary process with two kernel features applied. **Namespaces** limit what it can see (its own process list, network and file system). **Cgroups** limit what it can use (CPU, memory). An image is a stack of file-system layers. There is no virtual machine inside. Kubernetes schedules these processes across machines and sets their cgroup limits from the pod's requests and limits.

**Blockchain case.** A validator runs in Kubernetes with a CPU limit. Most of the time it is idle. When a block arrives it needs a burst of CPU, and the cgroup quota cuts it off partway through each scheduling period (**CPU throttling**). Processing a block stretches, and an attestation goes out late. The machine had idle cores the whole time.

**Animate.** A process inside see-through walls (namespaces), with a meter on its CPU and memory (cgroups). An image as stacked layers. A timeline of 100 ms periods: the validator's burst hitting the quota and freezing until the next period, while other cores sit idle.

**Sim.** A toy quota scheduler: a bursty job under a CPU limit per period. Measure completion time with and without the limit, and assert throttling stretches the burst even when the average use is low.

**Links.** Part 8. The System Design short on validator fleets. The Identity short on cloud accounts (least privilege) only if a card needs it.

**Sources.** Linux man pages `namespaces(7)` and `cgroups(7)`. Kubernetes docs, "Resource Management for Pods and Containers". Linux kernel docs on CFS bandwidth control (fetch).

### Part 11: os-latency-spikes, "Where do latency spikes come from?"

**Teach.** The System Design short on observability showed why p99 matters. This part is about its causes. The average request is fast, and the slow one waited on something:
- a garbage-collection pause or a lock;
- a queue behind a burst;
- a throttled CPU (Part 10);
- a page fault to disk (Parts 2 and 3);
- a noisy neighbour on the same host;
- a retransmitted packet (Part 9).

Each cause needs a different fix. Hedged requests (send a second copy after a delay) cut the tail when the cause is random.

**Blockchain case.** A validator must attest within a few seconds of the slot (fetch the timing spec, and say "at the time of writing"). Its median block processing is fast, but one block in a few hundred takes several times longer, and that attestation is late. Lining the slow blocks up against GC pauses, throttling and disk reads finds the cause.

**Animate.** A latency histogram with a long right tail. Each tail sample opening into its cause: GC bar, throttle freeze, disk fetch, retransmit. A deadline line on the slot timeline, a slow block crossing it. A hedged request racing a stuck one.

**Sim.** A toy service with rare random stalls of several kinds: measure p50 and p99, then remove one cause at a time and assert which one moves p99. A hedging toy: assert it cuts p99 when stalls are independent.

**Links.** Parts 8, 9 and 10. The System Design short on observability. The Distributed Systems short on backpressure. The Blockchain short on proof of stake (slots).

**Sources.** Dean and Barroso, "The Tail at Scale" (CACM, 2013). Ethereum consensus specs (slot timing and attestation deadline, fetch). Brendan Gregg, *Systems Performance*, methodology chapter.

### Part 12: os-profiling, "How do you find where the time goes?"

**Teach.** Guessing is wrong more often than not, so measure. A **sampling profiler** looks at the call stack many times a second. Functions that appear often are where the time goes. A **flame graph** stacks those samples: width is time, and the stack grows upward. On-CPU profiles show work; **off-CPU** profiles show waiting (locks, disk, network), which on-CPU profiles miss. Fix the widest bar, then measure again.

**Blockchain case.** After an upgrade, a node imports blocks more slowly. The on-CPU flame graph shows nothing wider. The off-CPU profile shows threads waiting on state reads from disk, because a cache setting changed. A second case: a wide bar in signature recovery, fixed by batching.

**Animate.** A stack sampled every few milliseconds, the samples stacking into a flame graph. Reading it: the widest plateau at the top is the hot spot. On-CPU and off-CPU graphs side by side, the waiting only visible in the second. Before and after a fix, the bar shrinking.

**Sim.** A toy program with known time per function and a sampler: build the flame-graph widths from samples and assert they converge on the true shares. Add a waiting function and assert only the off-CPU view shows it.

**Links.** Parts 3 and 11. The Go short on performance (pprof). The System Design short on observability.

**Sources.** Brendan Gregg, "Flame Graphs" (brendangregg.com) and "Off-CPU Analysis". Linux `perf` wiki, as a named example. Go `pprof` docs, as a named example.
