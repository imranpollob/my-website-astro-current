# Tokenization at Banks series: plan (2026-12-24)

A new playlist, **Tokenization at Banks** (id `tokenization`, slug prefix `tk-`), of 8 parts. It explains how banks and asset managers put money and securities on ledgers: tokenized deposits, permissioned chains, transfer rules, atomic settlement, private ledgers and links to public chains.

**Why it matters for the target roles.** Tokenization appears in 39 of 125 LinkedIn postings (2026-12-24), and Canton/Daml in 13 engineering ones: JPMorgan, Barclays, Citi, Morgan Stanley, DTCC, BNY, Mastercard, iCapital, Versana. Supports weeks 11–12 of the focus-roles syllabus.

**What already exists, and must not be retaught:**
- `bc-stablecoins`: pegs, reserves, redemption, collateral, algorithmic failure.
- `sd-token-issuer`: mint and redeem flows, mint budgets, freezing, reconciliation.
- `bc-bft-quorums`, `bc-bft-voting`: BFT quorums and voting.
- `bc-bridges`, `bc-bridge-hacks`, `sd-cross-chain-relayer`: bridges and relayers.
- `ds-distributed-transactions`: two-phase commit, sagas.
- `solidity-erc20`, `sd-ledger`, `sd-proof-of-reserves`.

## Series rules
Same as the Distributed Systems plan (`docs/distributed-systems-shorts-plan.md`), with these changes:
- **Engineer's view, not a finance course.** Each part explains a mechanism a bank's digital-asset engineer builds or runs, and why the bank wants it. No investment or legal advice; legal points (insurance, regulation) are stated only as the fetched source states them.
- **Cast.** Two banks ("Bank A", "Bank B"), a custodian, an asset manager, and Alice as a client. Mallory only where an attack is shown.
- **Never invent an institutional fact.** Named systems and pilots (JPMorgan Kinexys, BlackRock BUIDL, Canton Network, Swift experiments, Project Agorá, the GENIUS Act) are described only from fetched sources, with dates. Pilots and laws say "at the time of writing".
- **Sims.** Foundry for on-chain mechanics (ERC-3643-style transfer rules, DvP, coupon payment), using OpenZeppelin 5.7. Python toys for things that can't run in the checker (Canton's visibility model, a QBFT round, settlement-risk timelines), labelled as toys.
- Tags `[tokenization, interviews, blockchain]`. `draft: false`.

## Final order and dates
Three a day after Wallets and Smart Accounts: 2027-01-16 12:00 to 2027-01-18 18:00 UTC.

| Part | Slug | Title | Worked example | Date (UTC) | Music |
|---|---|---|---|---|---|
| 1 | tk-why | Why are banks putting money on a ledger? | A repo trade that settles in minutes, not days | 01-16 12:00 | deep-house |
| 2 | tk-deposits-vs-stablecoins | Tokenized deposit or stablecoin: what's the difference? | A company paying a supplier across two banks | 01-16 18:00 | focus |
| 3 | tk-permissioned-chains | What changes when banks run their own chain? | A consortium chain on a permissioned EVM | 01-17 06:00 | lofi-house |
| 4 | tk-transfer-rules | How does a token refuse a transfer? | Fund shares only verified investors may hold | 01-17 12:00 | marimba |
| 5 | tk-dvp | How do you swap a security for cash with no settlement risk? | A tokenized bond bought with tokenized deposits | 01-17 18:00 | chillhop |
| 6 | tk-private-ledgers | How can a shared ledger keep secrets? | Two banks and a custodian on a Canton-style ledger | 01-18 06:00 | acoustic |
| 7 | tk-interop | How do bank ledgers reach public chains? | A fund token used as collateral on Ethereum | 01-18 12:00 | space-star-sequencer |
| 8 | tk-asset-lifecycle | What happens to a tokenized bond after it's issued? | Paying coupons to 10,000 holders | 01-18 18:00 | zen-lullaby-gears |

### Part 1: tk-why, "Why are banks putting money on a ledger?"
**Teach.** Today a trade and its payment move on separate systems, often days apart (T+1 or T+2), so each side bears the risk the other fails. Banks keep separate books that must be reconciled. A shared ledger can settle the asset and the cash together, at any hour, and lets code run rules like collateral calls. It doesn't make the asset off chain disappear: the legal record and the real-world asset still matter.
**Worked example.** An intraday repo: Bank A lends cash to Bank B against bonds and gets it back the same afternoon, both legs on one ledger. Fetch a public description of JPMorgan Kinexys (formerly Onyx) repo or a similar live system.
**Animate.** Two timelines: trade, then days of matching and payment, versus one atomic step; two sets of books reconciling, versus one shared record.
**Sim.** Python toy: exposure over time for a T+2 trade versus atomic settlement; assert the peak exposure numbers.
**Links.** System Design: ledgers. The Blockchain short on why blockchains exist.
**Sources.** BIS or DTCC paper on settlement cycles (fetch); a JPMorgan Kinexys page (fetch).

### Part 2: tk-deposits-vs-stablecoins, "Tokenized deposit or stablecoin: what's the difference?"
**Teach.** A **tokenized deposit** is a bank's existing deposit, recorded as a token: the bank's liability, held only by its clients, and covered by deposit rules as the fetched source describes them. A **stablecoin** is a liability of an issuer backed by reserves, transferable to anyone allowed by the token. Different holders, different backing, different interoperability. Fetch the current US rules (the GENIUS Act) and say "at the time of writing".
**Worked example.** A company pays a supplier at another bank. With tokenized deposits, the two banks must settle with each other; with a stablecoin, the token itself moves, but the supplier holds an issuer's liability instead of a bank deposit.
**Animate.** Two balance sheets side by side: bank deposit relabelled as a token, versus an issuer with a reserve pile; a payment crossing banks in each model.
**Sim.** Python toy: balance sheets before and after a cross-bank payment in both models; assert that every sheet balances.
**Links.** Part 1. The Blockchain short on stablecoins. System Design: token issuers.
**Sources.** BIS paper on tokenized deposits (fetch); the GENIUS Act text or an official summary (fetch).

### Part 3: tk-permissioned-chains, "What changes when banks run their own chain?"
**Teach.** A permissioned EVM (Hyperledger Besu, as used in bank pilots) runs the same contracts, but only approved nodes join and only approved accounts send. Consensus uses a BFT protocol such as QBFT among known validators, so a block is final at once. The catch: by default every member sees every transaction, so privacy needs extra layers or separate networks.
**Worked example.** A consortium of five banks runs a chain with one validator each; a new bank joins by a vote; a block finalizes in one round; every bank can read every other bank's payments.
**Animate.** A gate around the node set; QBFT's rounds with known validators; a block marked final immediately; a transparent ledger where all five banks see one payment.
**Sim.** Python toy QBFT-style round with 5 validators: a block commits with 4 of 5 and stalls with 3; assert the counts. Fetch the Besu permissioning and QBFT docs for the rules shown.
**Links.** Part 1. The Blockchain shorts on BFT quorums and finality.
**Sources.** Hyperledger Besu docs: permissioning, QBFT (fetch).

### Part 4: tk-transfer-rules, "How does a token refuse a transfer?"
**Teach.** A regulated token must refuse transfers to people who aren't allowed to hold it. **ERC-3643** (T-REX) links each wallet to an on-chain identity with **claims** (for example "KYC passed", "accredited investor") from trusted issuers, and runs compliance rules (country limits, holder caps) before every transfer. An agent can freeze, force-transfer for a court order, and recover a lost wallet's balance to a new one.
**Worked example.** Shares of a tokenized fund: Alice (verified) receives; Mallory's unverified wallet is refused; a holder cap blocks the 101st holder; Bob loses his key and the agent moves his shares to his new wallet.
**Animate.** A transfer stopping at an identity check; claims as stamps on an ID card; a holder counter hitting its cap; a recovery moving Bob's balance.
**Sim.** Foundry: a simplified ERC-3643-style token with an identity registry and a holder cap (labelled simplified); assert allowed, refused and recovered transfers.
**Links.** The Solidity short on ERC-20. System Design: token issuers (freezing).
**Sources.** ERC-3643 text and the T-REX docs (fetch status).

### Part 5: tk-dvp, "How do you swap a security for cash with no settlement risk?"
**Teach.** **Principal risk**: one side delivers and the other doesn't. **Delivery versus payment** (DvP) makes the two legs one step: both move, or neither does. On one ledger it's a single transaction; across two ledgers it needs a lock with a deadline (a hash lock, as in payment channels) or a trusted coordinator.
**Worked example.** An asset manager buys a tokenized bond from Bank B, paying in Bank A's tokenized deposits. In one transaction both transfers succeed together; if the cash leg fails, the bond doesn't move.
**Animate.** Two arrows that must cross together; one failing and both rolling back; a two-ledger version with a hash lock and a deadline.
**Sim.** Foundry: a DvP contract swapping a security token for a cash token; assert atomicity when either leg fails. Python toy for the two-ledger hash lock with a timeout.
**Links.** Part 1. Distributed Systems: distributed transactions. The Blockchain short on Lightning (hash locks).
**Sources.** BIS or CPMI paper on DvP (fetch); a Project Agorá or similar pilot description (fetch).

### Part 6: tk-private-ledgers, "How can a shared ledger keep secrets?"
**Teach.** Banks won't share every trade with every member. In Daml and Canton, a contract names its **signatories** and **observers**, and each party's node stores only the contracts it is part of. A transaction can involve several parties, each seeing only their own part, and the nodes commit it together through a synchronizer. Contrast Part 3, where every member sees everything.
**Worked example.** Bank A, Bank B and a custodian: a bond trade between A and B is seen by both, the custodian sees only the custody leg, and Bank C sees nothing.
**Animate.** One transaction split into views, each lit for its parties; Bank C's node empty; a commit step where each node confirms only its view.
**Sim.** Python toy of party-based visibility: given contracts with signatories and observers, compute what each node stores; assert that no node holds a contract it isn't party to.
**Links.** Part 3. Distributed Systems: transactions and two-phase commit.
**Sources.** Daml and Canton docs: ledger model, privacy (fetch); Canton Network overview (fetch).

### Part 7: tk-interop, "How do bank ledgers reach public chains?"
**Teach.** Some tokenized assets live on public chains (with transfer rules from Part 4), so they can be used in public markets. Others live on private ledgers and need a link. The options: issue directly on a public chain, bridge between ledgers through a relayer or messaging network, or have a trusted party lock and mint. Each is a trust choice, and the bridge shorts show what fails.
**Worked example.** A tokenized money-market fund on Ethereum used as collateral (fetch BlackRock BUIDL's public description); a bank ledger sending an instruction to it through a messaging network (fetch a Swift or Chainlink CCIP experiment description).
**Animate.** A private island and a public chain with three kinds of bridge; a permissioned token on a public chain still refusing unverified holders.
**Sim.** Python toy: a lock-and-mint link where supply on both sides must match; assert the match through lock, mint, burn and release, and the break when a message is replayed without a used-ID check.
**Links.** Parts 3 and 4. The Blockchain shorts on bridges and bridge hacks. System Design: cross-chain relayers.
**Sources.** BUIDL fund page or press release (fetch); Swift or Chainlink tokenization interoperability report (fetch).

### Part 8: tk-asset-lifecycle, "What happens to a tokenized bond after it's issued?"
**Teach.** Issuance is the easy part. Coupons must be paid to whoever held the token on the **record date**; maturity redeems every token; court orders force transfers; lost keys need recovery. Paying many holders on chain needs a snapshot of holders and a **pull** design (holders claim) rather than one giant push loop. The bank's core ledger stays the golden record and must be reconciled with the chain.
**Worked example.** Paying a coupon to 10,000 holders: a push loop runs out of gas; a snapshot plus claims works, and reconciliation catches one holder whose claim failed.
**Animate.** A holder list frozen at the record date; a push loop hitting the gas ceiling; claims arriving one by one; a reconciliation row turning red then green.
**Sim.** Foundry: a coupon distributor with a balance snapshot and claims; assert correct payouts, no double claims, and that a holder who bought after the record date gets nothing. Python estimate of the push loop's gas against the block limit (fetch the limit).
**Links.** Parts 4 and 5. System Design: ledgers and proofs of reserves. The Solidity short on payments (pull over push).
**Sources.** ERC-3643 docs (corporate actions, if covered); OpenZeppelin ERC20Votes or snapshot patterns docs; an ICMA or bank paper on tokenized bonds (fetch).
