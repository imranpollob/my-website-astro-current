# Solidity series: beginner parts (2026-12-22)

The Solidity playlist grows from 24 to 30 parts. The Go and Rust playlists give each language basic its own short (types, collections, functions, interfaces) before the applied topics. Solidity packed the basics into one short, "What is inside a smart contract?", and moved on. Six new **conceptual** parts fill that gap, and the Foundry tool short moves from Part 2 to just before the first part that runs Foundry tools (the anvil reorg).

Everything in `docs/solidity-builder-brief.md` applies, with two changes:
- Read **this file** wherever the brief says `docs/solidity-expansion-plan.md`.
- **Name other shorts by their topic, never by their part number**: "the short on reverts showed that a low-level call does not revert for you", not "Part ten showed". The numbers have changed twice; topic names do not. Source titles look like "Solidity: What happens when a contract reverts?".

Series rules in section 1 of `docs/solidity-shorts-plan.md` still apply (solc 0.8.39, versioned docs at `https://docs.soliditylang.org/en/v0.8.39/`, no symbols in spoken text, code in figures, no exact gas numbers, colours, figure names). Tags `[solidity, blockchain]`. `draft: false`.

## Final order

New parts are in bold. Foundry moves and gets a new date; every other existing part keeps its date.

| Part | Slug | Title | Date (UTC) |
|---|---|---|---|
| 1 | solidity-why | Is Solidity the language of blockchain? | 09-13 12:00 |
| 2 | solidity-anatomy | What is inside a smart contract? | 09-15 12:00 |
| **3** | **solidity-types** | **Why does Solidity have no decimals?** | **09-15 15:00** |
| **4** | **solidity-data-locations** | **Why does a Solidity variable need a location?** | **09-15 18:00** |
| **5** | **solidity-collections** | **Why can't you loop over a Solidity mapping?** | **09-15 21:00** |
| 6 | solidity-visibility | Who can call a Solidity function? | 09-16 12:00 |
| **7** | **solidity-inheritance** | **How do Solidity contracts inherit?** | **09-16 15:00** |
| **8** | **solidity-calls** | **How does one contract call another?** | **09-16 18:00** |
| **9** | **solidity-deploy** | **How does a contract get deployed?** | **09-16 21:00** |
| 10 | solidity-selectors | How does a contract know which function you called? | 09-17 12:00 |
| 11 | solidity-events | What is an event log? | 09-18 12:00 |
| 12 | solidity-erc20 | What is an ERC-20 token? | 09-19 12:00 |
| 13 | solidity-deposits | Why can't you trust a Transfer event? | 09-20 12:00 |
| 14 | solidity-foundry | What is Foundry? | 09-21 06:00 (was 09-14 12:00) |
| 15 | solidity-anvil | How do you fake a reorg on your laptop? | 09-21 12:00 |
| 16 | solidity-reverts | What happens when a contract reverts? | 09-22 12:00 |
| 17 | solidity-payments | How should a contract pay people? | 09-22 18:00 |
| 18 | solidity-testing | How do you test a smart contract? | 09-23 12:00 |
| 19 | solidity-invariants | What is an invariant test? | 09-24 12:00 |
| 20 | solidity-evm | What does the EVM actually run? | 09-24 18:00 |
| 21 | solidity-storage | Where does a contract keep its data? | 09-25 12:00 |
| 22 | solidity-gas | What does gas pay for? | 09-25 18:00 |
| 23 | solidity-reentrancy | How does a reentrancy attack work? | 09-26 12:00 |
| 24 | solidity-signatures | How does a contract check a signature? | 09-26 16:00 |
| 25 | solidity-mev | Who sees your transaction first? | 09-26 20:00 |
| 26 | solidity-bugs | What breaks smart contracts? | 09-27 12:00 |
| 27 | solidity-openzeppelin | Why build on OpenZeppelin? | 09-28 12:00 |
| 28 | solidity-vaults | How does a vault price its shares? | 09-28 18:00 |
| 29 | solidity-proxies | How do you upgrade an immutable contract? | 09-29 12:00 |
| 30 | solidity-read-contracts | How do you read real DeFi code? | 09-30 12:00 |

Music for the new parts: types acoustic, data-locations chillhop, collections deep-house, inheritance focus, calls lofi-house, deploy marimba.

Every source URL below must be checked by the builder (HTTP 200, and the page says what the card claims). Drop any claim you cannot support.

## Part 3: solidity-types, "Why does Solidity have no decimals?"

**Teach.**
- The value types a beginner meets: bool, unsigned and signed integers in sizes from 8 to 256 bits, address, fixed-size bytes, and the dynamic bytes and string. Every variable starts at its zero value; there is no null.
- Each integer size has a range (the type's min and max). The short on reverts covers what happens on overflow since version 0.8; point to it in one sentence, do not reteach checked arithmetic or unchecked.
- There are no floating-point numbers. Money is counted in the smallest unit: one ether is ten to the eighteen wei, and a token has its own number of decimals. "1.5 ether" in code is a whole number of wei.
- Integer division rounds toward zero. Multiply before you divide, or a fee or a share rounds to nothing. This is the trap card.
- Conversions between sizes can cut off high bits; explicit conversion is required, and the compiler refuses an implicit narrowing.

**Animation ideas.** Number boxes of different widths filling with bits; a 1.5 ether value sliding along a ruler into its wei digits; a fee computed both ways, the divide-first version collapsing to zero; a value poured from a wide box into a narrow one and its high bits falling off.

**Already covered.** Overflow, checked arithmetic and unchecked (the short on reverts). State variables and the zero value of a mapping (the anatomy short). Do not reteach them.

**Sources.** Solidity docs: Types (value types, integers, address, fixed-size byte arrays, conversions); Units and Globally Available Variables (ether units). ethereum.org glossary or "intro to ether" for wei.

## Part 4: solidity-data-locations, "Why does a Solidity variable need a location?"

**Teach.**
- Reference types (arrays, structs, strings, bytes, mappings) need a data location: storage (kept on the chain between calls), memory (temporary, wiped after the call) or calldata (the read-only input of an external call).
- An analogy that holds: storage is a filing cabinet, memory is a whiteboard, calldata is a sealed letter you can read but not write on.
- Assignment rules: storage to memory makes a copy; storage to a local storage variable makes a reference; memory to memory is a reference.
- The classic bug: load a struct into memory, change it, and expect storage to change. It does not. Use a storage reference.
- Calldata for external inputs you only read avoids a copy. Mappings live only in storage.
- The short on storage later shows how storage is laid out in slots; do not teach slots here.

**Animation ideas.** Three places on screen (cabinet, whiteboard, letter); a struct copied to the whiteboard, edited there, the cabinet unchanged; the same edit through a storage reference changing the cabinet; the whiteboard wiped at the end of the call; trying to write on the sealed letter and the compiler error.

**Already covered.** State variables live in storage (the anatomy short). Slot layout (the storage short).

**Sources.** Solidity docs: Types, Data location and assignment behaviour; Reference types.

## Part 5: solidity-collections, "Why can't you loop over a Solidity mapping?"

**Teach.**
- A mapping answers "what is stored for this key", and every key already exists with the zero value. The anatomy short said this in one sentence; go deeper.
- A mapping has no length and no list of keys, so you cannot loop over it. If you need to list entries, keep an array of keys beside it.
- Nested mappings: who allowed whom to spend how much (a preview of ERC-20 allowances, named only).
- Arrays: fixed or dynamic, push, pop and length. Delete on an element resets it to zero and leaves a gap; the length does not change. Swap with the last element and pop to remove without a gap (order changes).
- Structs group fields; a mapping of structs is the usual record table.
- A loop over an array that anyone can grow can run out of gas and lock a function. One sentence, and point to the short on gas.

**Animation ideas.** A wall of numbered lockers that all exist and read zero; a hand trying to walk the lockers and finding no end; a key list beside the mapping that can be walked; an array with delete leaving a hole, then swap-and-pop closing it; a nested mapping as a grid of owners and spenders.

**Already covered.** The anatomy short (a mapping has every key). The gas short (why unbounded loops are dangerous). The ERC-20 short (allowances).

**Sources.** Solidity docs: Mapping types; Arrays (members push, pop, length); Structs; Operators involving LValues (delete). Solidity docs: Iterable mappings example, if used.

## Part 7: solidity-inheritance, "How do Solidity contracts inherit?"

**Teach.**
- A contract can inherit from others with the keyword is, and get their functions and state.
- A function marked virtual may be overridden; the child marks it override. Super calls the parent's version.
- Abstract contracts leave some functions unimplemented. Interfaces only declare functions, with no state and no code, and are how contracts describe each other.
- With several parents, Solidity orders them from "most base-like" to "most derived" (C3 linearization), and super follows that order. The order you write after is matters.
- The trap: a child that overrides a function and forgets to call super skips the parent's check (for example an access rule or a pause check).
- One sentence pointing to the short on OpenZeppelin, which builds on inheritance.

**Animation ideas.** A family tree of contracts with functions flowing down; an override replacing a parent's box, then super reaching back up; a diamond of parents flattened into one line with the call walking along it; the forgotten super call letting a request skip the guard.

**Already covered.** Modifiers (the anatomy short), visibility (the visibility short), OpenZeppelin (later).

**Sources.** Solidity docs: Contracts, Inheritance (function overriding, multiple inheritance and linearization); Abstract contracts; Interfaces.

## Part 8: solidity-calls, "How does one contract call another?"

**Teach.**
- To call a deployed contract you need its address and its interface; the interface turns the address into something you can call like a normal function.
- Inside the called contract, the message sender is now the calling contract, not the person who started the transaction. Each hop changes the sender.
- Ether can be sent with the call. A call to a view function costs no state change.
- If the called contract reverts, a typed call reverts the caller too, and the whole transaction rolls back. The short on reverts covers low-level calls and try and catch; point to it.
- Calling another contract hands it control until it returns. One sentence pointing forward to the short on reentrancy. Delegatecall (running another contract's code in your own storage) gets one sentence and a pointer to the short on proxies.

**Animation ideas.** Contracts as offices with an address plate; a call as an arrow carrying a labelled envelope, the sender label changing at each hop; Ether coins riding along; a revert in the last office bubbling back and undoing every change along the path.

**Already covered.** msg.sender as the caller (the anatomy short), tx.origin vs msg.sender (the visibility short), reverts and low-level calls (the reverts short), selectors (the selectors short, which comes next and explains how the call finds the function).

**Sources.** Solidity docs: Contracts, Function calls (external function calls); Interfaces; Units and Globally Available Variables (msg.sender, msg.value).

## Part 9: solidity-deploy, "How does a contract get deployed?"

**Teach.**
- Deploying is a transaction with no recipient that carries the creation code. The EVM runs it once: the constructor runs, and its result is the runtime code that is stored at the new address. The constructor itself is not in the stored code.
- The new address is known in advance: from the deployer's address and nonce (CREATE), or from the deployer, a salt and the code's hash (CREATE2).
- A contract can deploy another with the keyword new, and with a salt for CREATE2.
- Immutable values are written into the runtime code at deploy time; constants are written in at compile time.
- After deployment the code cannot change. One sentence pointing to the short on proxies.
- The trap: during its constructor a contract has no code yet, so a check "is the caller a contract, by code size" can be bypassed by calling from a constructor.

**Animation ideas.** A construction site: creation code builds the building, the scaffolding (constructor) is removed and only the runtime code stays; an address computed from inputs on a calculator before anything exists; the same salt and code giving the same address twice; a constructor sneaking past a "no contracts allowed" door.

**Already covered.** The constructor runs once (the anatomy short). Bytecode and the EVM (the EVM short). Upgrades (the proxies short).

**Sources.** Solidity docs: Contracts, Creating contracts; Salted contract creations (create2); Constant and immutable state variables; Constructors. EIP-1014 (CREATE2). Ethereum yellow paper section 7 or ethereum.org on contract deployment.

## Lead tasks (not for builders)

- Renumber every existing part as in the table, move Foundry's date, regenerate share images.
- Six existing shorts speak another part's number ("part ten", "Part twenty"): evm, gas, mev, payments, signatures, vaults. Reword each to name the topic, re-narrate, rerun its figures.py, and re-review.
- Add a note to `docs/solidity-expansion-plan.md` pointing here.
