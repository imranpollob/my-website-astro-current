# Blockchain series: plan (2026-12-22)

A new playlist, **Blockchain** (id `blockchain`), of 34 parts from beginner to advanced. It covers the concepts an engineer is asked about in blockchain interviews: hashes and keys, blocks and consensus, nodes and wallets, finality, scaling, bridges, markets and security.

The shorts are **conceptual explainers**, not a course in any tool or language. Each part teaches one idea, why it matters, and the classic trap, with animation doing most of the teaching. There is no code to read on most cards. Numbers come from small Python simulations that the checker runs (see the builder brief).

## Series rules

- **One idea per part, built from earlier parts.** Each part names the earlier part it builds on in one sentence ("Part three showed how a Merkle root commits to a list"), and never reteaches it. Later parts are not named (they may not exist yet), except as "a later part".
- **Cross-playlist pointers.** Some ideas already have a short in another playlist. Point to it in one sentence and a source link; do not reteach it. **Name another playlist's short by its topic, never by its part number** ("the Solidity short on signatures", source title "Solidity: How does a contract check a signature?"): the Solidity playlist is being renumbered. The part numbers below only identify the short today:
  - Web Part 1, `public-key-encryption`: public and private keys.
  - Solidity Part 8, `solidity-deposits`: why a Transfer event is not proof of payment.
  - Solidity Part 9, `solidity-anvil`: faking a reorg locally.
  - Solidity Part 14, `solidity-evm`: the EVM's stack machine.
  - Solidity Part 15, `solidity-storage`: contract storage slots.
  - Solidity Part 16, `solidity-gas`: what gas pays for.
  - Solidity Part 18, `solidity-signatures`: ECDSA in a contract, ecrecover, replay.
  - Solidity Part 19, `solidity-mev`: front-running and sandwiches seen from a contract.
  - Go Part 20, `go-json-rpc`: talking to a node over JSON-RPC.
  - Go Part 25, `go-reorg-safe`: code that survives a reorg.
  Links use `https://imranpollob.com/shorts/<slug>/`.
- **Shared cast.** People are Alice, Bob and Carol. An attacker is Mallory. Amounts are small whole numbers of coins (Bitcoin parts) or ether (Ethereum parts). Validators are V1, V2, ...
- **Shared vocabulary.** Use these words the same way everywhere: block, header, block hash, parent hash, chain, fork, reorg, confirmation, finality (probabilistic or economic), validator, miner, node, full node, light client, mempool, transaction, signature, address, state, state root, Merkle root, rollup, sequencer, bridge.
- **Facts that change with upgrades must come from a fetched primary source, never from this plan or from memory.** Examples: blobs per block, the maximum effective balance of a validator, withdrawal and exit queue rules, whether proposer-builder separation is enshrined yet, rollup proof windows, Solana's slot time. If a number is likely to change, say "at the time of writing" in the text, or show the idea without the number.
- **Chains named are real.** Bitcoin and Ethereum are the main examples; Solana and Lightning have their own parts. No price talk, no investment advice, no token promotion.
- **Hacks named are real and sourced.** Use the incident's post-mortem or a reputable write-up (rekt.news, the project's own report, Chainalysis, the SEC or DOJ filing). State only what the source says.
- **Interview focus without an interview line.** The quiz asks the questions an interviewer would ask. The recap does not have an "in an interview, say" line.
- Tags: `[blockchain, interviews]`, plus `crypto` on parts 2, 3, 4, 13, 20 and 26.
- `draft: false`.

## Final order and dates

Three parts a day from 2026-12-02, at 06:00, 12:00 and 18:00 UTC.

| Part | Slug | Title | Date (UTC) | Music |
|---|---|---|---|---|
| 1 | bc-why-blockchain | What problem does a blockchain solve? | 12-02 06:00 | acoustic |
| 2 | bc-hash-functions | What makes a hash function trustworthy? | 12-02 12:00 | chillhop |
| 3 | bc-merkle-trees | How does a Merkle tree prove one item? | 12-02 18:00 | deep-house |
| 4 | bc-keys-addresses | How does a private key become an address? | 12-03 06:00 | focus |
| 5 | bc-chained-blocks | Why can't anyone rewrite an old block? | 12-03 12:00 | lofi-house |
| 6 | bc-consensus | How do strangers agree without a boss? | 12-03 18:00 | marimba |
| 7 | bc-proof-of-work | How does proof of work choose the next block? | 12-04 06:00 | space-star-sequencer |
| 8 | bc-forks | What happens when two blocks arrive at once? | 12-04 12:00 | zen-lullaby-gears |
| 9 | bc-utxo-accounts | Coins or balances: how does a chain keep score? | 12-04 18:00 | acoustic |
| 10 | bc-state-root | How does Ethereum fit its whole state into one hash? | 12-05 06:00 | chillhop |
| 11 | bc-nodes | What does a node actually do? | 12-05 12:00 | deep-house |
| 12 | bc-transaction-life | What happens between send and final? | 12-05 18:00 | focus |
| 13 | bc-hd-wallets | How does a wallet make every key from twelve words? | 12-06 06:00 | lofi-house |
| 14 | bc-key-custody | Where should the keys live? | 12-06 12:00 | marimba |
| 15 | bc-proof-of-stake | How does proof of stake replace mining? | 12-06 18:00 | space-star-sequencer |
| 16 | bc-finality | What does final really mean? | 12-07 06:00 | zen-lullaby-gears |
| 17 | bc-bft-quorums | Why does BFT need two thirds of the votes? | 12-07 12:00 | acoustic |
| 18 | bc-bft-voting | How do validators vote a block final? | 12-07 18:00 | chillhop |
| 19 | bc-gasper | How does Ethereum's consensus work? | 12-08 06:00 | deep-house |
| 20 | bc-bls | How can thousands of validators sign as one? | 12-08 12:00 | focus |
| 21 | bc-scaling | Why can't a chain just make bigger blocks? | 12-08 18:00 | lofi-house |
| 22 | bc-rollups | What is a rollup? | 12-09 06:00 | marimba |
| 23 | bc-rollup-proofs | How does a rollup prove it is honest? | 12-09 12:00 | space-star-sequencer |
| 24 | bc-sequencers | Who orders a rollup's transactions? | 12-09 18:00 | zen-lullaby-gears |
| 25 | bc-data-availability | What is data availability? | 12-10 06:00 | acoustic |
| 26 | bc-zero-knowledge | What is a zero-knowledge proof? | 12-10 12:00 | chillhop |
| 27 | bc-solana | How does Solana run transactions in parallel? | 12-10 18:00 | deep-house |
| 28 | bc-lightning | How does Lightning pay without touching the chain? | 12-11 06:00 | focus |
| 29 | bc-bridges | How do bridges move tokens between chains? | 12-11 12:00 | lofi-house |
| 30 | bc-bridge-hacks | Why do bridges get hacked? | 12-11 18:00 | marimba |
| 31 | bc-stablecoins | How does a stablecoin hold a dollar? | 12-12 06:00 | space-star-sequencer |
| 32 | bc-pbs | Who builds the block? | 12-12 12:00 | zen-lullaby-gears |
| 33 | bc-staking-risks | What can go wrong with staking? | 12-12 18:00 | acoustic |
| 34 | bc-exchange-deposits | How should an exchange count a deposit? | 12-13 06:00 | chillhop |

The date field is `2026-12-DDTHH:00:00Z`.

The outline notes in `~/Coding/blockchain-ecosystem/learning/` (modules m1 to m9) cover most of these topics in depth and list good primary sources. Use them as a map only: every fact on a card must be checked against a primary source you fetched.

---

## Beginner: foundations

### Part 1: bc-why-blockchain, "What problem does a blockchain solve?"

**Teach.** Two people who do not trust each other, and no bank between them. A shared ledger everyone can copy. The double-spend problem: Mallory sends the same coin to Bob and to Carol. What a blockchain adds: one agreed order of transactions, that no single party controls and anyone can check. What it costs: speed, energy or capital, and complexity. When a plain database is the right answer (one trusted operator).

**Animate.** A ledger copied to many laptops; Mallory's two conflicting payments racing to different copies; the copies disagreeing; an agreed order resolving it (the mechanism is left to later parts). A decision tree: is there one party everyone trusts? Then use a database.

**Sim.** None needed beyond a toy that replays two orders of the same transactions and shows two different final balances.

**Sources.** Bitcoin whitepaper (bitcoin.org/bitcoin.pdf), sections 1 and 2. ethereum.org "What is Ethereum" / intro to blockchains. NIST IR 8202 "Blockchain Technology Overview" (nvlpubs.nist.gov), including its "do you need a blockchain" flow.

### Part 2: bc-hash-functions, "What makes a hash function trustworthy?"

**Teach.** A hash turns any data into a short fixed-size fingerprint. Three properties: hard to reverse (preimage resistance), hard to find another input with the same fingerprint (second preimage), hard to find any two inputs that collide (collision resistance). The avalanche effect: change one letter and about half the bits flip. Bitcoin uses SHA-256 (double SHA-256 for block hashes); Ethereum uses Keccak-256, which is not the same as the standardised SHA3-256 (different padding). Why a fingerprint lets you commit to data without showing it.

**Animate.** Text flowing into a blender and out as a fixed-length hex string; one letter changed and the flipped bits lighting up (count from the sim); a pigeonhole picture for why collisions must exist yet are infeasible to find; keccak vs SHA3 of the empty string side by side.

**Sim.** SHA-256 of two inputs one letter apart and the count of differing bits; Keccak-256 (pycryptodome, or `cast keccak` in `cmd/`) vs `hashlib.sha3_256` of the empty string, with the known-answer values asserted.

**Links.** Web Part 1 for keys (not taught here).

**Sources.** NIST FIPS 180-4 (SHA-256). NIST FIPS 202 (SHA-3) and the Keccak team's page on the padding difference (keccak.team). Ethereum yellow paper or ethereum.org glossary for Keccak-256. Bitcoin developer guide on block hashing (developer.bitcoin.org).

### Part 3: bc-merkle-trees, "How does a Merkle tree prove one item?"

**Teach.** Hash pairs of items, then pairs of hashes, up to one root. The root commits to every item. A proof for one item is the sibling hashes along its path, about log2(n) hashes, not the whole list. A light client checks a payment with the proof and a block header. Bitcoin duplicates the last hash when a level is odd, and this caused a real bug (CVE-2012-2459): two different lists with the same root.

**Animate.** Four, then eight transactions as leaves; hashes climbing to the root; one leaf picked, its siblings glowing, the verifier recomputing the path; a changed leaf breaking the root; the odd-level duplicate trick and the two lists with one root.

**Sim.** Build a Merkle tree over 8 items with SHA-256, produce and verify a proof, count hashes (3 for 8 items, and for a million items about 20), and show the duplicate-leaf collision.

**Links.** Part 2 for hashes.

**Sources.** Bitcoin whitepaper section 7 and 8 (reclaiming disk space, simplified payment verification). Bitcoin developer reference, Merkle trees (developer.bitcoin.org). CVE-2012-2459 (nvd.nist.gov or the Bitcoin Core source comment in `consensus/merkle.cpp`). Ralph Merkle's original patent or paper reference, if used.

### Part 4: bc-keys-addresses, "How does a private key become an address?"

**Teach.** A private key is a random 256-bit number. The public key is that number times a fixed point on the secp256k1 curve: easy one way, infeasible to undo. An Ethereum address is the last 20 bytes of the Keccak-256 hash of the public key. A Bitcoin address hashes the public key with SHA-256 then RIPEMD-160 and encodes it (Base58Check or bech32). The address is a hash so it is shorter and hides the public key until you spend. Losing the private key loses the funds; nobody can reset it. EIP-55 checksum capital letters catch typos.

**Animate.** A dice roll making a 256-bit number; a point hopping around a curve many times (toy curve over a small field for the picture, labelled as a toy); the public key falling into the Keccak blender and the last 20 bytes being cut off; mixed-case checksum letters lighting up when one character is mistyped.

**Sim.** Derive the address of a well-known test key (private key 1, whose Ethereum address is public and documented) and assert it; compute the EIP-55 checksum with the EIP's own test vectors; a toy curve over a small prime field for the picture only.

**Links.** Web Part 1 for public and private keys. Solidity Part 18 for signatures in contracts.

**Sources.** SEC 2 (secg.org, secp256k1 parameters). Ethereum yellow paper appendix F or ethereum.org accounts page. EIP-55. Bitcoin developer guide, addresses; BIP-173 (bech32).

### Part 5: bc-chained-blocks, "Why can't anyone rewrite an old block?"

**Teach.** A block header holds the hash of the previous header. Change an old transaction and its Merkle root changes, so its header hash changes, so every later header no longer points to it. To rewrite history you must redo every block after it, faster than everyone else adds new ones. Hashing alone does not stop a rewrite; the cost of making blocks does (the next parts).

**Animate.** Headers as boxes linked by their parent hash; one old transaction edited, red spreading down the chain as each link breaks; the forger re-making blocks while the honest chain keeps growing ahead.

**Sim.** A toy chain of 6 blocks with SHA-256 headers; edit block 2 and list which links break.

**Links.** Parts 2 and 3.

**Sources.** Bitcoin whitepaper sections 3 and 4. Bitcoin developer reference, block headers. ethereum.org blocks page.

### Part 6: bc-consensus, "How do strangers agree without a boss?"

**Teach.** Many nodes must agree on one order of transactions while some are offline, slow or lying. Safety (no two honest nodes finalise different histories) and liveness (the chain keeps making progress). The Sybil problem: anyone can make a thousand fake identities, so votes must cost something: computing power (proof of work) or locked capital (proof of stake). Two families: longest-chain (Nakamoto) and vote-based (BFT). FLP in one sentence: in a fully asynchronous network (messages arrive, but with no limit on delay) no deterministic protocol can guarantee both if even one node may crash, so real systems assume the delay eventually has a limit (partial synchrony, Dwork, Lynch and Stockmeyer 1988).

**Animate.** Nodes on a map with messages flying between them, some slow, one lying; Mallory spawning many fake identities that win a one-name-one-vote count, then losing when votes cost a resource; a two-branch tree of the two families leading to later parts.

**Sim.** A Sybil vote count: one-identity-one-vote vs resource-weighted.

**Links.** Part 5. Later parts cover proof of work, proof of stake and BFT.

**Sources.** Bitcoin whitepaper section 4. Douceur, "The Sybil Attack" (2002). Fischer, Lynch, Paterson 1985 (FLP). Lamport, Shostak, Pease, "The Byzantine Generals Problem" (1982). ethereum.org consensus mechanisms page.

### Part 7: bc-proof-of-work, "How does proof of work choose the next block?"

**Teach.** Miners change a nonce until the header hash is below a target. Finding one takes many tries; checking it takes one hash. The difficulty adjusts so blocks keep a steady pace (Bitcoin: every 2016 blocks, aiming for ten minutes). The chain with the most total work wins (not the most blocks). A miner's chance is its share of the hash power. The 51 percent attack: a majority can rewrite recent blocks and double-spend, but cannot steal coins without keys.

**Animate.** A nonce counter spinning, hashes scrolling past a target line, one dipping below and lighting the block; the verifier doing one hash; a difficulty dial turning as hash power doubles; two miners racing with pie slices of power; a majority miner overtaking the honest chain.

**Sim.** A toy miner with a small target, average tries vs target; Bitcoin's retarget formula on an example (with the 4x clamp); the whitepaper's attacker-catch-up probability for a few values of q and z (the paper's own table, asserted).

**Links.** Parts 5 and 6.

**Sources.** Bitcoin whitepaper sections 4 and 11 (the probability table). Bitcoin developer guide, proof of work and difficulty. Bitcoin Core `pow.cpp` (CalculateNextWorkRequired) on GitHub.

### Part 8: bc-forks, "What happens when two blocks arrive at once?"

**Teach.** Two miners find a block at nearly the same time; the network splits for a moment. Each node follows the chain with the most work it has seen. The next block breaks the tie; the losing block becomes stale and its transactions return to the mempool. This is a reorg. Why exchanges wait for confirmations, and why "six confirmations" is a rule of thumb, not a law. Soft and hard forks (rule changes) are a different kind of fork; one sentence each.

**Animate.** Two blocks spreading across a map in two colours; nodes split; the next block landing on one side; the other side switching over and its block fading, its transactions dropping back into the pool; a confirmations counter.

**Sim.** Race simulation of honest miners with network delay: how often a tie happens per block for a given delay and block time; reorg depth histogram.

**Links.** Part 7. Solidity Part 9 (faking a reorg) and Go Part 25 (code that survives a reorg).

**Sources.** Bitcoin developer guide, block chain forks. Bitcoin whitepaper section 5. ethereum.org on forks (for hard forks). Decker and Wattenhofer, "Information Propagation in the Bitcoin Network" (2013), for stale rates, if used.

## Intermediate: state, nodes and keys

### Part 9: bc-utxo-accounts, "Coins or balances: how does a chain keep score?"

**Teach.** Bitcoin's UTXO model: coins are unspent outputs; a transaction consumes whole outputs and creates new ones, with change back to yourself and the leftover as the fee. Ethereum's account model: each address has a balance and a nonce, updated in place. Trade-offs: UTXOs are easy to check in parallel and help privacy; accounts are simpler for contracts. The account nonce stops replay and orders a sender's transactions.

**Animate.** Alice's coins as separate notes; paying 3 from a 5 note: the 5 is consumed, 3 to Bob, 1.9 back as change, 0.1 to the miner; the same payment in the account model as two numbers changing; the nonce ticking up.

**Sim.** A tiny UTXO set and an account map, same payments, same final holdings; fee equals inputs minus outputs.

**Links.** Part 4 for addresses.

**Sources.** Bitcoin developer guide, transactions. ethereum.org accounts and transactions pages. Ethereum yellow paper (world state). 

### Part 10: bc-state-root, "How does Ethereum fit its whole state into one hash?"

**Teach.** The state is every account's balance, nonce, code and storage. Ethereum stores it in a Merkle Patricia trie and puts its root in each block header. Any change to any account changes the root. A light client can check one balance with a proof against the root. Each contract's storage has its own trie whose root sits in the account. Verkle trees and stateless clients as a one-sentence look ahead (verify status).

**Animate.** Accounts as leaves under a trie keyed by hashed address; one balance changing and the hashes along its path updating up to a new root in the header; a proof path for one account.

**Sim.** A simplified trie (labelled as simplified) or a binary Merkle tree over sorted accounts to show the root change and the proof length; do not claim real Ethereum roots unless computed with a real implementation and checked against a published test vector.

**Links.** Part 3 for Merkle proofs. Solidity Part 15 for storage slots.

**Sources.** ethereum.org Merkle Patricia trie page. Ethereum yellow paper appendix D. ethereum.org "Verkle trees" page for status.

### Part 11: bc-nodes, "What does a node actually do?"

**Teach.** A full node downloads blocks, re-executes every transaction, checks every rule and keeps the current state. It gossips transactions and blocks with peers, keeps a mempool, and answers JSON-RPC. An archive node also keeps every past state. A light client keeps headers and asks for proofs. Since the Merge an Ethereum node is two programs: an execution client and a consensus client, talking over the Engine API. Running your own node means you trust no one about the chain.

**Animate.** A node as a building with rooms: peer-to-peer door, mempool waiting room, execution engine, state database, RPC window; a block arriving and being re-executed; the execution and consensus clients passing a payload back and forth.

**Sim.** None required; if a number appears (for example storage sizes), it must come from a dated primary source.

**Links.** Go Part 20 (JSON-RPC). Rust Part 28 (Rust codebases that run blockchains), optional.

**Sources.** ethereum.org nodes and clients page; ethereum.org "node architecture" page. Engine API spec (github.com/ethereum/execution-apis). Bitcoin developer guide, P2P network.

### Part 12: bc-transaction-life, "What happens between send and final?"

**Teach.** The full path of one Ethereum transaction: build, sign, send to a node, wait in the mempool, picked by the block producer by fee, included in a block, executed (success or revert, both cost gas), receipt and logs, then more blocks on top, then finality. Fees under EIP-1559: base fee (burned) plus priority tip. A stuck transaction and replacing it with the same nonce and a higher fee.

**Animate.** One envelope travelling through the stages, a timeline bar filling; base fee rising and falling with full and empty blocks (EIP-1559's 12.5 percent rule); a stuck envelope replaced by one with the same nonce and higher tip.

**Sim.** EIP-1559 base fee update over a run of full and empty blocks, with the EIP's formula asserted.

**Links.** Part 9 (nonce). Solidity Part 16 (gas) and Part 19 (who sees your transaction first).

**Sources.** ethereum.org transactions page and gas page. EIP-1559. go-ethereum docs on the transaction pool, if used.

### Part 13: bc-hd-wallets, "How does a wallet make every key from twelve words?"

**Teach.** BIP-39: random entropy plus a checksum becomes 12 or 24 words; the words plus an optional passphrase become a 512-bit seed (PBKDF2 with HMAC-SHA512, 2048 rounds). BIP-32: the seed becomes a master key and chain code; child keys are derived from a parent, forming a tree. Hardened vs normal children, and why leaking one normal child private key plus the parent public key leaks the parent. BIP-44 paths (for example m/44'/60'/0'/0/0 for the first Ethereum account). Back up the words, never the individual keys.

**Animate.** Dice to bits to words with the checksum bits; words into the PBKDF2 mill and out as a seed; a tree of keys growing from the seed, a path lighting up; the normal-child leak shown as a lock opening upwards.

**Sim.** Must pass the official BIP-39 test vectors (Trezor's vectors.json, a few asserted) and the BIP-32 test vector 1 (master and at least one child, asserted). Vendor the BIP-39 English wordlist into `sims/` from the BIPs repo (record its URL and SHA-256 in the report).

**Links.** Part 4 (keys to addresses).

**Sources.** BIP-39, BIP-32, BIP-44 (github.com/bitcoin/bips). SLIP-44 for coin types.

### Part 14: bc-key-custody, "Where should the keys live?"

**Teach.** Hot and cold storage. A hardware wallet or HSM keeps the key inside a device that only signs. Multisig: m of n keys must sign (on-chain, visible, each key separate). MPC and threshold signatures: the key is never whole; parties hold shares and sign together, producing one ordinary signature. Social recovery and smart contract wallets in one sentence. The real risks: a single point of failure, the signing machine being compromised, and blind signing (the Bybit 2025 incident: signers approved a transaction whose real effect was hidden; verify the details from the incident reports).

**Animate.** A key in a vault vs in a laptop; 2-of-3 multisig as three locks, any two open the door; MPC as a key cut into shares that never meet, each share contributing to one signature; a signer's screen showing one thing while the transaction does another.

**Sim.** Shamir secret sharing 2-of-3 over a prime field (reconstruct from any two, fail with one), labelled as the secret-sharing idea behind MPC; not a full threshold ECDSA.

**Links.** Parts 4 and 13. Solidity Part 18.

**Sources.** NIST SP 800-57 (key management) for the general principles. Shamir, "How to Share a Secret" (1979). Safe (safe.global) docs on multisig. Bybit incident: the exchange's own statement, the FBI PSA of February 2025, and a reputable analysis.

## Intermediate: consensus

### Part 15: bc-proof-of-stake, "How does proof of stake replace mining?"

**Teach.** Validators lock stake instead of burning energy. A proposer is picked at random, weighted by stake, for each slot; a committee attests to blocks. Rewards for doing the job; penalties for being offline; slashing (a small cut up front for a lone offender, about 1/4096 of the stake in the current fork, then a correlation penalty that grows when many are slashed together; take the numbers from the spec) for provable cheating, such as signing two blocks for the same slot. The Sybil defence is the capital at stake. Ethereum switched in the Merge (September 2022). Nothing-at-stake and long-range attacks in one sentence each, and how slashing and weak subjectivity answer them.

**Animate.** Mining rigs fading out, a vault of stake appearing; a slot clock with a random proposer lit each slot; attestations as ticks flowing in; a double-signing validator caught with two signed blocks and its stake shrinking.

**Sim.** Stake-weighted proposer selection over many slots, counts proportional to stake.

**Links.** Parts 6 and 7.

**Sources.** ethereum.org proof-of-stake pages (rewards and penalties, attack and defense). Ethereum consensus specs (github.com/ethereum/consensus-specs), for slot and epoch lengths and slashing rules. ethereum.org on the Merge.

### Part 16: bc-finality, "What does final really mean?"

**Teach.** Probabilistic finality (proof of work): each new block makes a rewrite less likely, never impossible. Economic finality (Ethereum): once a checkpoint is finalized, reverting it requires burning at least a third of all staked ether through slashing. Instant finality (BFT chains such as those built on CometBFT): a block is final when committed. Ethereum's three tags: latest (head), safe, finalized, and roughly how long finalized takes (verify from the specs: two epochs). What happens when finality stalls.

**Animate.** Three columns, one per kind; a probability curve falling with each confirmation; a checkpoint locking with a padlock after two epochs; the three RPC tags as markers on a chain.

**Sim.** The whitepaper's catch-up probability vs confirmations (reuse Part 7's formula); epoch time from slot time times slots per epoch, from the spec.

**Links.** Parts 7, 8, 15. Go Part 25.

**Sources.** ethereum.org on finality and the "safe" and "finalized" block tags. Ethereum JSON-RPC spec (block tags). CometBFT docs. Bitcoin whitepaper section 11.

### Part 17: bc-bft-quorums, "Why does BFT need two thirds of the votes?"

**Teach.** Byzantine nodes can lie and send different messages to different peers. With n validators and up to f Byzantine, a decision needs a quorum of 2f+1 votes. Any two quorums of 2f+1 out of 3f+1 overlap in at least f+1 validators, so at least one honest validator is in both, and an honest validator never votes for two conflicting blocks. With only 3f validators, two quorums can overlap only in liars. Why two thirds appears everywhere. Safety vs liveness when more than a third go offline.

**Animate.** Two overlapping circles of voters for n = 4, f = 1 (quorum 3, overlap 2); the overlap shrinking to only the liar when n = 3; general formula as a bar.

**Sim.** Enumerate all quorum pairs for n = 4 and n = 3 with f = 1 and assert the minimum honest overlap.

**Links.** Part 6.

**Sources.** Lamport, Shostak, Pease (1982). Castro and Liskov, "Practical Byzantine Fault Tolerance" (OSDI 1999). Bracha and Toueg, or any textbook chapter on quorum intersection, if used.

### Part 18: bc-bft-voting, "How do validators vote a block final?"

**Teach.** The PBFT-style pattern used by Tendermint (CometBFT): a proposer proposes; validators prevote; on 2f+1 prevotes they precommit; on 2f+1 precommits the block is committed. Two rounds of voting stop a split. Locking: a validator that precommitted stays locked on that block unless it sees a newer polka. A round times out and moves to a new proposer if the proposer is down. Communication cost grows with n squared, which limits validator counts; HotStuff in one sentence.

**Animate.** Four validators around a table, messages as arrows: propose, prevote, precommit, commit; one validator Byzantine sending conflicting votes and failing to split the others; a proposer going silent and the round timer passing the turn.

**Sim.** A 4-node round with one Byzantine node, asserting no two honest nodes commit different blocks over random message orders.

**Links.** Part 17.

**Sources.** CometBFT docs (consensus overview). Buchman, Kwon, Milosevic, "The latest gossip on BFT consensus" (2018). Castro and Liskov (1999). Yin et al., "HotStuff" (PODC 2019).

### Part 19: bc-gasper, "How does Ethereum's consensus work?"

**Teach.** Two pieces. LMD-GHOST picks the head: at each fork, follow the branch with the most recent attestation weight (not the longest). Casper FFG finalizes: at epoch boundaries, checkpoints get justified with two thirds of stake voting a link, and finalized when the next one is justified too. Slashing conditions: no double vote, no surround vote. Why both: the fork choice keeps the chain moving even when finality stalls; finality gives a point that cannot revert without slashing a third.

**Animate.** A block tree with attestation weights adding up branch by branch, the head moving to the heavier subtree; checkpoints at epoch boundaries turning justified then finalized; a surround vote drawn as one arc enclosing another and getting slashed.

**Sim.** LMD-GHOST on a small tree with weights (head selection asserted); FFG justification and finalization over a few epochs with given vote fractions.

**Links.** Parts 15, 16, 17.

**Sources.** Buterin et al., "Combining GHOST and Casper" (arXiv 2003.03052). Ethereum consensus specs, fork choice and phase0 beacon chain. ethereum.org Gasper page.

### Part 20: bc-bls, "How can thousands of validators sign as one?"

**Teach.** Ethereum has hundreds of thousands of validators; checking each signature separately would be too slow. BLS signatures on the BLS12-381 curve can be added together: many signatures on the same message become one signature, checked against the sum of public keys with one pairing check. The rogue-key attack (Mallory picks a public key that cancels others) and its fix, proof of possession. Why Bitcoin uses Schnorr (BIP-340) and MuSig2 for a similar goal, in one sentence.

**Animate.** A crowd of signatures folding into one; public keys adding into one; the verify check as a balance scale; Mallory's rogue key cancelling the honest keys, then being blocked by a proof-of-possession gate.

**Sim.** Use py_ecc (in the shared env) for real BLS12-381: sign one message with several keys, aggregate, verify with FastAggregateVerify; show that a wrong message fails. Do not hand-roll pairings. Show the rogue-key idea in words or a labelled toy, not as a working attack.

**Links.** Part 4 for keys. Part 19 for attestations.

**Sources.** IETF draft-irtf-cfrg-bls-signature. Ethereum consensus specs (BLS signature usage). Boneh, Drijvers, Neven, "Compact Multi-Signatures for Smaller Blockchains" (2018). BIP-340, BIP-327 (MuSig2).

## Advanced: scaling and other designs

### Part 21: bc-scaling, "Why can't a chain just make bigger blocks?"

**Teach.** Throughput is limited on purpose: every full node re-executes every transaction. Bigger or faster blocks mean more bandwidth, storage and CPU, so fewer people can run a node, so the network centralises. Faster blocks also mean more stale blocks and forks (Part 8). The scalability trilemma: decentralisation, security, scalability. The paths: layer 2 (rollups), sharding of data, and specialised high-throughput chains that accept bigger hardware (Solana, a later part).

**Animate.** A slider for block size; node count dropping as hardware cost rises; stale rate rising as block time shrinks; a triangle with three corners and a dot that can't touch all three.

**Sim.** The stale-rate simulation from Part 8 with a range of block times and a fixed propagation delay.

**Links.** Parts 8 and 11.

**Sources.** ethereum.org scaling page. Vitalik Buterin, "Why sharding is great" (vitalik.eth.limo), trilemma section. Croman et al., "On Scaling Decentralized Blockchains" (2016).

### Part 22: bc-rollups, "What is a rollup?"

**Teach.** A rollup executes transactions off the main chain, then posts the transaction data and a new state root to it. Because the data is on layer 1, anyone can rebuild the state, and users can exit even if the rollup operator disappears. Cheap because many transactions share one layer-1 posting. The bridge contract on layer 1 holds deposits and releases withdrawals once the new state is accepted. Rollup vs sidechain (a sidechain has its own validators and its own security).

**Animate.** A bus collecting passengers (transactions) off the highway, driving them as one vehicle onto layer 1; data and state root posted to a layer-1 contract; the operator vanishing and a user rebuilding the state from posted data to exit.

**Sim.** Cost sharing: fixed cost per batch plus per-transaction data, cost per transaction falling with batch size (illustrative units, labelled; no real fee numbers).

**Links.** Part 21. Part 3 and 10 for roots.

**Sources.** ethereum.org layer 2 and rollups pages. Vitalik Buterin, "An Incomplete Guide to Rollups" (2021). L2BEAT (l2beat.com) for the stages framework, if mentioned.

### Part 23: bc-rollup-proofs, "How does a rollup prove it is honest?"

**Teach.** Optimistic rollups assume the new state is right and allow a challenge window; anyone can post a fraud proof, and an interactive bisection game narrows the dispute down to one instruction, which layer 1 executes. Withdrawals wait for the window (verify the current length from the main rollups' docs). Zero-knowledge (validity) rollups post a proof that the state transition is correct, checked by a layer-1 contract; withdrawals do not wait for a challenge window. Trade-offs: proving cost and complexity vs waiting time.

**Animate.** Optimistic: a state root posted with a timer; a challenger and the poster bisecting a list of steps until one step remains; layer 1 executing that one step and slashing the liar. Validity: a proof badge attached to the root and checked instantly.

**Sim.** Bisection on a trace of 1024 steps with one wrong step: rounds needed equal log2(1024) = 10.

**Links.** Part 22. Part 26 for zero knowledge (a later part, do not teach how proofs work here).

**Sources.** ethereum.org optimistic rollups and zero-knowledge rollups pages. Optimism docs (fault proofs) and Arbitrum docs (BoLD or the current challenge protocol) for window and game. zkSync or Starknet docs for validity proofs, if used.

### Part 24: bc-sequencers, "Who orders a rollup's transactions?"

**Teach.** Most rollups have one sequencer that orders transactions and gives fast soft confirmations. A centralised sequencer can censor or reorder, and can go down. Escape hatches: forced inclusion through layer 1, so a censored user can still get in after a delay. Shared and decentralised sequencing, and based rollups (layer-1 proposers do the ordering) as the paths forward. Sequencer ordering and MEV.

**Animate.** A single traffic controller ordering cars; a car being held back; the user driving around through the layer-1 lane and being forced in after a delay; the controller collapsing and traffic stopping while layer 1 still works.

**Sim.** None required.

**Links.** Parts 22, 23. Solidity Part 19 (MEV).

**Sources.** Optimism docs (sequencer, forced transactions via the OptimismPortal). Arbitrum docs (sequencer, delayed inbox, force inclusion). L2BEAT risk analysis framework. Justin Drake, "Based rollups" post on ethresear.ch.

### Part 25: bc-data-availability, "What is data availability?"

**Teach.** A state root is useless if nobody can get the data behind it: without the data, nobody can rebuild the state or prove fraud. Data availability means the data was published so anyone could download it. Ethereum's blobs (EIP-4844, proto-danksharding): cheap data attached to blocks, kept for a limited time (verify: about 18 days), with a separate fee market. Data availability sampling: erasure-coded data lets light nodes check a few random pieces and be confident the whole was published (PeerDAS; verify the current status). Alternative DA layers (Celestia, EigenDA) in one sentence.

**Animate.** A sealed box with a label (the root) and nobody able to open it; blobs riding beside a block and expiring after a timer; erasure coding as a picture split into pieces where any half rebuilds it; light nodes sampling random squares.

**Sim.** Reed-Solomon-style erasure coding over a small prime field (any k of 2k points recover the polynomial); probability that s random samples all land on available pieces when half is withheld (0.5 to the s).

**Links.** Parts 22 and 23.

**Sources.** EIP-4844. ethereum.org danksharding page. Ethereum consensus specs (blob retention). Al-Bassam, Sonnino, Buterin, "Fraud and Data Availability Proofs" (2018). EIP-7594 (PeerDAS) for status.

### Part 26: bc-zero-knowledge, "What is a zero-knowledge proof?"

**Teach.** Prove you know something, or that a computation was done right, without revealing the secret. Three properties: completeness, soundness, zero knowledge. The interactive version (prover commits, verifier challenges, prover responds), with the classic cave or the Schnorr identification protocol, and repetition driving cheating odds down. Fiat-Shamir turns it non-interactive by hashing. SNARKs (short proofs, some need a trusted setup) vs STARKs (no trusted setup, bigger proofs, hash-based). Where they are used: validity rollups (Part 23), private payments.

**Animate.** The cave: Peggy enters a side, Victor shouts a side, she comes out of it; the cheating chance halving each round; a Schnorr exchange with a commitment, a challenge and a response checked on a toy group; a hash replacing Victor.

**Sim.** Schnorr identification over a small labelled toy group (prime-order subgroup), completeness asserted, a cheater's success rate over many runs about one over the challenge space; Fiat-Shamir version with SHA-256.

**Links.** Part 2 (hashes), Part 23 (validity rollups).

**Sources.** Goldwasser, Micali, Rackoff (1985). Quisquater et al., "How to Explain Zero-Knowledge Protocols to Your Children". Schnorr (1991). ethereum.org zero-knowledge proofs page. Ben-Sasson et al. on STARKs (eprint 2018/046).

### Part 27: bc-solana, "How does Solana run transactions in parallel?"

**Teach.** Every Solana transaction lists up front every account it will read or write. The runtime (Sealevel) runs transactions in parallel when their write sets do not overlap, and serialises those that touch the same account. Contrast with the EVM, which runs one at a time because it cannot know in advance what a contract will touch. Proof of History as a verifiable clock that orders events before consensus, in one or two sentences. Trade-offs: high hardware requirements; hot accounts become a bottleneck.

**Animate.** Transactions as cards with their account lists; a scheduler placing non-conflicting cards in parallel lanes; two cards both writing account A forced into one lane; a hash chain ticking as a clock with events stamped into it.

**Sim.** A scheduler: given transactions with read and write sets, group them into parallel batches (reads can share, writes conflict) and count the batches.

**Links.** Part 21. Solidity Part 14 (the EVM runs one call at a time).

**Sources.** Solana docs (transactions, accounts, programs). Anatoly Yakovenko, "Sealevel: Parallel Processing Thousands of Smart Contracts" (Solana blog). Solana whitepaper (Proof of History). Agave validator docs, if used.

### Part 28: bc-lightning, "How does Lightning pay without touching the chain?"

**Teach.** Two people lock bitcoin in a 2-of-2 multisig on chain (the funding transaction). They then trade signed but unbroadcast transactions that update who owns what. Only the latest state matters: each update revokes the old one, and broadcasting an old state lets the other side take everything (the penalty). Payments route across several channels using HTLCs: a hash lock that pays when the receiver reveals the secret, and a time lock that refunds otherwise, so every hop is paid or none is. Closing posts one transaction. Limits: liquidity per channel, being online.

**Animate.** A shared jar with two locks; balance slider moving with each payment, old receipts being torn (revoked); Mallory broadcasting an old receipt and losing the jar; a payment hopping Alice to Bob to Carol with the secret travelling back to unlock each hop.

**Sim.** HTLC routing: the secret's hash at each hop, unlocking in reverse order; a channel state sequence where broadcasting a revoked state gives the penalty outcome.

**Links.** Part 9 (UTXOs), Part 14 (multisig).

**Sources.** Poon and Dryja, "The Bitcoin Lightning Network" (2016). BOLT specifications (github.com/lightning/bolts), BOLT 2 and 3. Bitcoin developer docs on timelocks (BIP-65, BIP-112).

## Advanced: cross-chain, markets and security

### Part 29: bc-bridges, "How do bridges move tokens between chains?"

**Teach.** Tokens do not move; a bridge locks them on chain A and mints a wrapped version on chain B, then burns and releases to go back. The hard part is how chain B learns that the lock happened: trusted multisig or committee, external validator networks or oracles, light-client verification of the other chain's consensus, or a rollup's native bridge that inherits layer-1 security. Liquidity networks as another design. The wrapped token is only as good as the bridge's ability to redeem it.

**Animate.** A vault on chain A and a printer on chain B; a message carrier between them; the carrier types: a committee of signers, a light client checking headers, a rollup bridge; the burn-and-release path back.

**Sim.** A lock-and-mint ledger asserting supply on B equals locked on A after a sequence, and the broken invariant if a fake mint message is accepted.

**Links.** Part 22 (rollup bridges), Part 14 (multisig).

**Sources.** ethereum.org bridges page. Vitalik Buterin's post on why cross-chain bridges are less secure (reddit r/ethereum, January 2022), if used. L2BEAT bridges risk framework. IBC docs (Cosmos) for light-client bridging.

### Part 30: bc-bridge-hacks, "Why do bridges get hacked?"

**Teach.** A bridge holds a large pile of locked tokens and trusts a message about another chain, so it is a prime target. Three real failure types with sources: stolen validator keys (Ronin, March 2022: attackers controlled 5 of 9 validator keys), a signature verification bug (Wormhole, February 2022: a deprecated function let an attacker skip verification and mint), and a bad initialization making every message valid (Nomad, August 2022: a trusted root of zero let anyone copy the exploit). The defences: more independent signers, verifying the other chain's consensus, rate limits, audits, and monitoring.

**Animate.** For each case, the bridge's door: five of nine keys copied; a guard who checks the wrong badge; a door left propped open and a crowd copying the first thief.

**Sim.** A threshold signer toy: 5-of-9 with k keys held by one party; a message verification function with and without the root-of-zero bug.

**Links.** Part 29. Part 14 (keys). Solidity Part 20 (what breaks smart contracts).

**Sources.** Ronin's own post-mortem (Sky Mavis / Ronin blog) and the FBI attribution statement. Wormhole incident report (Wormhole or Jump Crypto) and a reputable analysis. Nomad's post-mortem and a reputable analysis (for example Coinbase or Immunefi). rekt.news entries for each.

### Part 31: bc-stablecoins, "How does a stablecoin hold a dollar?"

**Teach.** Three designs. Fiat-backed: a company holds cash and treasury bills and redeems tokens one for one (trust the issuer and its attestations; it can freeze addresses). Crypto-collateralised: users lock more crypto than they borrow (over-collateralised), and positions below a threshold are liquidated (MakerDAO, now Sky). Algorithmic: supply expands and contracts with a sister token; Terra's UST lost its peg in May 2022 in a death spiral. The peg holds only as long as redemption or arbitrage works.

**Animate.** A token next to a bank vault; a crypto vault with a collateral ratio gauge, the price of the collateral falling and a liquidation triggering; the UST and LUNA loop: redemptions minting more LUNA, its price falling, confidence collapsing.

**Sim.** A collateral position with a ratio threshold under a falling price, liquidation at the right step; a toy mint-and-burn loop showing dilution (labelled as a toy, not a model of Terra).

**Links.** Part 29 (wrapped tokens), Solidity Part 7 (ERC-20).

**Sources.** Circle USDC transparency page and terms; Tether's transparency page. MakerDAO/Sky docs (vaults, liquidation). Federal Reserve FEDS Notes or the NY Fed staff report on Terra's collapse, and the SEC complaint against Terraform Labs. BIS bulletin on stablecoins, if used.

### Part 32: bc-pbs, "Who builds the block?"

**Teach.** The proposer has the right to choose the block, and ordering is worth money (MEV). Specialised builders compete to make the most valuable block and bid for the slot; relays sit between builders and proposers so the proposer cannot steal the block before signing (MEV-Boost). This is proposer-builder separation done off-protocol. Risks: few builders and relays, censorship, trust in relays. Enshrined PBS (EIP-7732) and inclusion lists as the planned protocol answers; verify their current status and fork.

**Animate.** A proposer at a counter receiving sealed bids from builders through a relay; the proposer signing a header blind, then the relay revealing the body; a pie chart of builders (only from a dated source, or drawn as an unnamed shape); an inclusion list forcing a transaction in.

**Sim.** A sealed-bid round with builder values; the proposer's payoff with and without the commit-reveal (blind signing prevents theft).

**Links.** Solidity Part 19 (MEV from a contract's view). Part 15 (proposers).

**Sources.** ethereum.org PBS page and MEV page. Flashbots MEV-Boost docs. EIP-7732. EIP-7805 (FOCIL inclusion lists) for status.

### Part 33: bc-staking-risks, "What can go wrong with staking?"

**Teach.** Slashing for double signing, often caused by running the same keys on two machines for "redundancy". A lone slashed validator loses only a small cut up front (about 1/4096 in the current fork; confirm in the spec); the big loss is the correlation penalty: slashing is worse when many validators are slashed together, which punishes shared infrastructure. Inactivity leak: if finality stops, offline validators lose stake until the online ones exceed two thirds again. Liquid staking tokens and concentration (one protocol holding a large share of stake). Restaking: reusing stake to secure other services multiplies slashing risk. Withdrawal and exit queues mean you cannot leave instantly (verify current rules).

**Animate.** Two machines with the same key both signing, and the stake shrinking; many validators slashed together with a bigger cut; the inactivity leak draining offline stake until the online share crosses two thirds; one pile of stake reused by several services, each with its own slashing rule.

**Sim.** Inactivity leak toy with the spec's quadratic form (verify constants from the spec, or keep it relative and labelled); correlation penalty as a function of the fraction slashed in the window (from the spec's formula).

**Links.** Parts 15, 16, 19.

**Sources.** Ethereum consensus specs (slashing, inactivity penalties; the current fork's constants). ethereum.org proof-of-stake rewards and penalties page. EigenLayer docs (restaking and slashing). ethereum.org staking withdrawals page.

### Part 34: bc-exchange-deposits, "How should an exchange count a deposit?"

**Teach.** The capstone: put the earlier ideas to work. Give each user their own deposit address (derived from a key tree, Part 13). Watch the chain through your own node (Part 11), not a third-party explorer. Credit only after enough confirmations or finality (Parts 8 and 16), and handle reorgs by reversing unconfirmed credits. For tokens, read the receipt and the actual balance change, not just a Transfer event (Solidity Part 8). Sweep funds to cold storage (Part 14). Every step closes a real attack: double-spend after a reorg, fake token contracts, internal calls a naive scanner misses.

**Animate.** A deposit pipeline as a conveyor: address, detection, confirmation counter, credit, sweep to a vault; a reorg pulling a block back and the credit reversing; a fake token with the right symbol rejected because its contract address is wrong.

**Sim.** A credit ledger over a toy chain with a reorg at depth 2, credits only after N confirmations, asserting no double credit.

**Links.** Parts 8, 11, 13, 14, 16. Solidity Part 8, Go Part 25.

**Sources.** ethereum.org on finality and block tags. Bitcoin developer guide on confirmations. Kraken or Coinbase support pages on confirmation counts (dated, as examples only). Solidity Part 8 and Go Part 25 links.
