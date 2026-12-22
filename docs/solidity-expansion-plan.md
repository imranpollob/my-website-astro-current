# Solidity series: expansion plan (2026-12-22)

> **Renumbered again on 2026-12-22.** Six beginner parts were added and Foundry moved to Part 14; the current order is in `docs/solidity-beginner-plan.md`. Part numbers in this file are from the 24-part order.

The Solidity playlist grows from 18 to 24 parts. The shorts are **conceptual explainers**, not a tutorial course: each new part teaches one idea a learner needs to understand smart contracts and their security. Syntax tours, tool walkthroughs and command lists are out of scope.

The series rules in section 1 of `docs/solidity-shorts-plan.md` still apply (solc 0.8.39, versioned docs, wording to get right, no symbols in spoken text, code in figures, figure names, tags). One rule is clarified here: **no exact gas numbers on cards**. Relative bars drawn to scale from a real run are fine when the card says "on one run".

## Final order

New parts are in bold. Existing parts keep their dates; parts 11 to 18 were renumbered.

| Part | Slug | Title | Date (UTC) |
|---|---|---|---|
| 1 | solidity-why | Is Solidity the language of blockchain? | 09-13 12:00 |
| 2 | solidity-foundry | What is Foundry? | 09-14 12:00 |
| 3 | solidity-anatomy | What is inside a smart contract? | 09-15 12:00 |
| 4 | solidity-visibility | Who can call a Solidity function? | 09-16 12:00 |
| 5 | solidity-selectors | How does a contract know which function you called? | 09-17 12:00 |
| 6 | solidity-events | What is an event log? | 09-18 12:00 |
| 7 | solidity-erc20 | What is an ERC-20 token? | 09-19 12:00 |
| 8 | solidity-deposits | Why can't you trust a Transfer event? | 09-20 12:00 |
| 9 | solidity-anvil | How do you fake a reorg on your laptop? | 09-21 12:00 |
| 10 | solidity-reverts | What happens when a contract reverts? | 09-22 12:00 |
| **11** | **solidity-payments** | **How should a contract pay people?** | **09-22 18:00** |
| 12 | solidity-testing | How do you test a smart contract? | 09-23 12:00 |
| 13 | solidity-invariants | What is an invariant test? | 09-24 12:00 |
| **14** | **solidity-evm** | **What does the EVM actually run?** | **09-24 18:00** |
| 15 | solidity-storage | Where does a contract keep its data? | 09-25 12:00 |
| **16** | **solidity-gas** | **What does gas pay for?** | **09-25 18:00** |
| 17 | solidity-reentrancy | How does a reentrancy attack work? | 09-26 12:00 |
| **18** | **solidity-signatures** | **How does a contract check a signature?** | **09-26 16:00** |
| **19** | **solidity-mev** | **Who sees your transaction first?** | **09-26 20:00** |
| 20 | solidity-bugs | What breaks smart contracts? | 09-27 12:00 |
| 21 | solidity-openzeppelin | Why build on OpenZeppelin? | 09-28 12:00 |
| **22** | **solidity-vaults** | **How does a vault price its shares?** | **09-28 18:00** |
| 23 | solidity-proxies | How do you upgrade an immutable contract? | 09-29 12:00 |
| 24 | solidity-read-contracts | How do you read real DeFi code? | 09-30 12:00 |

Every source URL below must be checked by the builder (HTTP 200, and the page says what the card claims). Drop any claim you cannot support. Solidity docs links use the versioned path `https://docs.soliditylang.org/en/v0.8.39/`.

## Part 11: solidity-payments, "How should a contract pay people?"

Music chillhop. Tags `[solidity, blockchain]`.

**Teach.**
- A contract holds Ether and can send it. Part 3 showed payable functions and receive; recall in one sentence.
- Three ways to send: transfer, send, and a low-level call with a value. Transfer and send pass only a small fixed gas allowance (2300), so a payment to a smart contract wallet that does any work fails. The call passes the gas along and returns a success flag. Part 10 showed that a low-level call does not revert for you: check the flag.
- Push payments in a loop: one recipient that refuses Ether (a contract whose receive reverts) blocks the payment to everyone. This is the idea of a denial of service.
- Pull payments: record what each person is owed, and let each one withdraw. One bad recipient now only hurts itself.
- Ether can arrive without calling you (a block reward to a coinbase address, a self-destructing contract still sends its balance after EIP-6780). So never treat the contract's balance as your own books, and never check it with strict equality.
- One forward pointer: "Part seventeen shows why the order of lines inside withdraw matters." Do not teach reentrancy here.

**Animation ideas.** Ether as coins moving from the contract to recipients; the gas allowance as a small fuel tank that runs dry; a payout loop stopping at the refusing recipient while the rest wait; the pull version with a ledger and each person collecting; coins arriving through a side door the books never see.

**Already covered.** Payable and receive (Part 3), low-level calls do not revert (Part 10), reentrancy (Part 17). Do not reteach them.

**Sources.** Solidity docs: Units and Global Variables (members of address types); Security Considerations (sending and receiving Ether); Common Patterns (withdrawal from contracts). EIP-6780. Consensys smart contract best practices, external calls (favor pull over push).

## Part 14: solidity-evm, "What does the EVM actually run?"

Music acoustic. Tags `[solidity, blockchain]`.

**Teach.**
- The compiler turns Solidity into bytecode: a list of one-byte instructions called opcodes. The EVM runs them one by one.
- The EVM is a stack machine with 256-bit words. Walk a tiny computation (push two, push three, add) with the stack animated.
- The places data lives at this level: the stack, memory (scratch space that grows), storage (lasts between transactions, Part 15 goes deeper), calldata (the input, Part 5 showed its layout). Name the opcodes that touch each (for example SLOAD and SSTORE), no gas numbers.
- Real bytecode starts with a dispatcher: it reads the first four bytes of calldata and jumps to the matching function. Tie back to Part 5 selectors. Show trimmed, real output from `forge inspect` or `cast disassemble`.
- A revert is an opcode too (Part 10).
- Inline assembly (Yul) lets you write these steps directly. Real libraries use it for speed or for things Solidity cannot express, and it skips Solidity's safety checks. Concept only: what it is and why to read it with care, not how to write it.

**Animation ideas.** Bytecode bytes lighting up as a program counter moves; the stack growing and shrinking; four labelled rooms (stack, memory, storage, calldata) with opcodes as doors; the dispatcher as a switchboard routing a selector.

**Already covered.** Selectors and calldata (Part 5), reverts (Part 10). Storage slots are Part 15, gas is Part 16: point to them, do not teach them.

**Sources.** ethereum.org Ethereum Virtual Machine page; evm.codes (opcode reference); Solidity docs: Inline Assembly, Yul, Layout in Memory; Foundry book on `forge inspect` and `cast disassemble`.

## Part 16: solidity-gas, "What does gas pay for?"

Music lofi-house. Tags `[solidity, blockchain]`.

**Teach.**
- Every opcode has a gas cost. The sender sets a gas limit and pays for the gas used.
- The fee: gas used times the price. Since EIP-1559 the price is a base fee, which is burned, plus a priority tip to the block builder.
- Out of gas: every change is undone, but the gas used is still paid.
- Storage writes cost the most. Touching a slot the first time in a transaction (cold) costs more than touching it again (warm), from EIP-2929. Clearing a slot earns a refund, capped by EIP-3529.
- A block has a gas limit, so a loop over a list that keeps growing can stop fitting in any block. Point forward: "Part twenty shows how that locks a contract."
- Cheaper code is mostly fewer storage trips: read a storage value once into a local, use constant and immutable, take arguments as calldata, pack small values together (Part 15). Show relative cost bars from a real `forge` gas report or snapshot, no numbers on the card.

**Animation ideas.** A fuel gauge draining as opcodes run; a receipt splitting the fee into burned and tip; a cold vault door that is heavy the first time and light after; a growing loop that overflows the block; before-and-after bars.

**Already covered.** Storage layout and packing (Part 15), loops that lock a contract (Part 20). Point, do not reteach.

**Sources.** ethereum.org Gas and Fees page; EIP-1559; EIP-2929; EIP-3529; evm.codes; Foundry book gas reports and gas snapshots; Solidity docs on constant and immutable state variables.

## Part 18: solidity-signatures, "How does a contract check a signature?"

Music space-star-sequencer. Tags `[solidity, blockchain, security]`.

**Teach.**
- A signature proves that the owner of an address approved a message, without that owner sending a transaction. Someone else can carry it to the chain.
- The contract hashes the message and recovers the signer's address with ecrecover, then compares it with the expected signer. Ecrecover returns the zero address on a bad signature, so check for it.
- EIP-191 adds a prefix, so a signed message can never be read as a transaction.
- EIP-712 signs typed, structured data with a domain (name, version, chain id, contract address). Wallets can show it readably, and a signature for one contract or chain cannot be used on another.
- Replay: the same valid signature used twice. Fix with a nonce that is used up, and a deadline. Part 20 lists replay among the bug classes; this part shows the mechanism.
- ERC-2612 permit: approve a spender with a signature instead of a transaction (Part 7 showed approve).
- Use a vetted library (OpenZeppelin ECDSA) because raw ecrecover accepts a second, flipped form of each signature (malleability).
- Watch out: packing two variable-length values together can give the same bytes for different inputs.

**Animation ideas.** A signed cheque carried by a courier; the hash as a fingerprint; ecrecover turning the signature back into an address and matching it to a name tag; the domain stamp that a second chain rejects; a nonce counter ticking so the second use bounces.

**Already covered.** Approve and transferFrom (Part 7), the bug list (Part 20). Point, do not reteach.

**Sources.** Solidity docs: Units and Global Variables (ecrecover), ABI spec (non-standard packed mode and its collision warning); EIP-191; EIP-712; EIP-2612; OpenZeppelin Contracts 5.x ECDSA and EIP712 docs. Use forge-std `vm.sign` in tests so every signature on a card comes from a real run. Never show a real private key; use `makeAddrAndKey` style test keys.

## Part 19: solidity-mev, "Who sees your transaction first?"

Music focus. Tags `[solidity, blockchain, security]`.

**Teach.**
- A transaction waits in a public pool before it is in a block. Anyone can read it. The block builder picks the order.
- Value that comes from choosing the order is called MEV.
- Front-running: someone sees a profitable transaction and gets theirs in first with a higher tip.
- A sandwich on a swap: buy before the victim, sell after. The victim gets a worse price. The defence is a minimum amount out (slippage limit) and a deadline. Show it with a small constant-product pool in a Foundry test, so the numbers come from a real run.
- Commit, then reveal: hide a choice behind a hash first, show it later, so nobody can copy it.
- On-chain randomness is not secret: block values such as prevrandao and the timestamp are known to or influenced by the block producer. Use a verifiable randomness service or commit and reveal.
- Private transaction relays exist (describe in words, no product promotion).

**Animation ideas.** A waiting room with glass walls; a builder sorting envelopes; a price curve with the sandwich pushing the victim's point up the curve; the slippage limit as a tripwire that reverts; two sealed envelopes opened later.

**Already covered.** Movable spot prices and flash loans (Part 20). This part is the ordering mechanism behind them; point once.

**Sources.** ethereum.org Maximal Extractable Value page; Solidity docs: Units and Global Variables (block.prevrandao, block.timestamp); Uniswap v2 docs on swaps and amountOutMin; Consensys smart contract best practices, front-running; Flashbots docs (private transactions).

## Part 22: solidity-vaults, "How does a vault price its shares?"

Music zen-lullaby-gears. Tags `[solidity, blockchain, security]`.

**Teach.**
- A vault pools one token and gives out shares. Shares are a claim on a part of the pool.
- Price: new shares equal assets deposited times total shares divided by total assets. Walk two deposits, then a gain, then a redeem.
- ERC-4626 is the standard interface (deposit, mint, withdraw, redeem, and preview functions). Part 7 showed what a shared interface buys.
- Rounding: whole-number division always rounds, so the vault rounds against the user (Part 20 named this rule; this part shows why).
- The inflation attack: the first depositor puts in one unit, then sends a large amount straight to the vault. The next depositor's shares round down to zero, and the attacker takes their deposit. Show it with a real Foundry test.
- Defences: virtual shares and a decimal offset (OpenZeppelin's ERC4626), or seed the vault with a first deposit.

**Animation ideas.** A pie of shares growing as tokens pour in; the share price as a ratio on a balance scale; the donation tipping the scale so a deposit buys zero slices; the virtual offset adding phantom slices that make the attack cost more than it wins.

**Already covered.** The vault and its invariant (Part 13), audited building blocks (Part 21), rounding against the user (Part 20). Point, do not reteach.

**Sources.** EIP-4626; ethereum.org ERC-4626 page; OpenZeppelin Contracts 5.x ERC4626 guide (inflation attack section) and API.
