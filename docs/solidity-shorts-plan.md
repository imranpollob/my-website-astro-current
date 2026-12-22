# Solidity series: shorts plan

Source outline: `~/Coding/blockchain-ecosystem/learning/languages/solidity.md` (11 sections, 1225 lines).
Plan date: 2026-12-09. **18 shorts, all published 2026-12-10** (dated 2026-09-13 to 2026-09-30). Approved by the owner on 2026-12-09 (18 parts, September dates).
This file is blueprint Step 2 (the card plan) for the whole series. Steps 1 and 3–7 run per short.

> **Expanded to 24 parts on 2026-12-22.** Six conceptual parts were added (payments, EVM, gas, signatures, MEV, vaults) and the later parts renumbered. The current order and the new parts' plans are in `docs/solidity-expansion-plan.md`; part numbers in this file are the original ones.

## 1. Series rules

**Facts.** solidity.md is the outline, not a source. Every fact comes from the sources listed under each short. All source URLs below returned HTTP 200 on 2026-12-09 (solana.com and updraft.cyfrin.io rate-limited the check with 429). Step 1 of each short still checks that the page says what the card claims. Facts with no support are dropped.

**Docs version.** Solidity 0.9.0 shipped on 2026-12-08 and `docs.soliditylang.org/en/latest/` now describes it. Every snippet in this series is compiled with **solc 0.8.39**, so cite the versioned docs: `https://docs.soliditylang.org/en/v0.8.39/...`. In those docs, the contract topics (visibility, modifiers, functions, events, errors, inheritance, interfaces, libraries, immutables) are anchors in `contracts.html`, not separate pages.

**Wording to get right:**
- Reentrancy is the classic bug, but solidity.md's section 8 says most real exploits are **wrong assumptions in protocol logic**, made worse by flash loans. Do not say "most hacks come from reentrancy".
- Not every big protocol is upgradeable (Morpho Blue's core is not). Say "many protocols use proxies". Do not say any bug class is "the #1 interview topic".
- "Up to three indexed parameters" is true for normal events. Anonymous events have no signature topic and can index four.
- The mapping slot formula `keccak256(abi.encode(key, slot))` is shown for an **address** key only. Other key types (strings, bytes) are encoded differently: link the storage layout page, do not generalise.
- Exact gas numbers change with forks and warm or cold access. Say "most expensive", "cheap", and link evm.codes. No gas figures on cards.
- `require` with a custom error compiles on 0.8.39 (it did not on older compilers). Show `revert CustomError()` as the main form.

**Dropped from solidity.md:** the role counts, the jobs table and every link into the private repo (tracker, prep files, chainwatch, M-modules); the study schedule, checkpoint and resource table; the version-news box (0.9.0, release numbers, "this machine has a 0.8.11 shim"). The self-check and interview questions are reused as quiz questions. "chainwatch" becomes "an indexer" or "a deposit watcher".

**Text and code.** Code appears only in figures. Body text is narrated, so it has no symbols and names code in words ("the message sender", "a payable function", "the transfer event"). Each short reuses solidity.md's analogy for that topic (vending machine, workshop, menu with item codes, receipts, flight simulator, bank vault and desk, contractor in your house).

**Code in figures:** the same conventions as the Go and Rust series (blueprint "Code in figures"):
- `class="code"` (Fira Code, ligatures off), at least 13px, about 40 characters per line and 9 lines. Longer code becomes a diagram.
- Code window: Panel `#003a32` rect, rx 10. Keywords Lime `#b9e769`, identifiers Lime-white `#e6f5c8`, comments and strings Muted `#c4d8cc`, the bad line Coral `#ff6f59`.
- Escapes: `&#123;` `&#125;` for braces, `&lt;` `&gt;` for `<` `>` and for the arrow in `mapping(address =&gt; uint256)`, `&amp;&amp;` for `&&`.
- **Every snippet shown compiles** with solc 0.8.39 under Foundry (forge 1.4.1), and every test shown passes. A card about a failing test or a revert shows real output from a real run (shortened, never invented). Hex values (selectors, topics, slots, calldata) come from real `cast` runs. The anvil dev private key never appears on a card.
- Foundry scratch project with forge-std and OpenZeppelin Contracts v5.7.0 already installed: `/tmp/claude-1000/s/318158291327/scratchpad/solcheck/`. It holds the guide's Vault, MiniToken, BadBank, AllowlistToken and ToyProxy with passing tests (13 of 13).

**Figure file names.** The registry kebab-cases on lower-to-upper boundaries, so write acronyms in Pascal style with one capital: `Erc20Token.astro` → `erc20-token`, `UupsProxy.astro` → `uups-proxy`. Never `ERC20Token` (→ `erc20token`) or single-letter words.

**Tags.** All parts get `[solidity, blockchain]`. Parts 14 and 15 add `security`.

**Playlist.** `playlist: { id: solidity, part: k }`. Playlist title "Solidity", SEO title "Learn Solidity for Smart Contracts and Security".

**Dates.** One short per day at 12:00 UTC, Part 1 first: Part *k* is 2026-09-(12 + *k*), so Part 1 is 2026-09-13 and Part 18 is 2026-09-30, the day before Identity Part 1. Every part is built with `draft: true` and published after the source check and build.

**Music.** Continues the rotation after Rust Part 19 (`marimba`):

| Parts | Track |
|---|---|
| 1, 9, 17 | lofi-house |
| 2, 10, 18 | acoustic |
| 3, 11 | zen-lullaby-gears |
| 4, 12 | space-star-sequencer |
| 5, 13 | focus |
| 6, 14 | deep-house |
| 7, 15 | chillhop |
| 8, 16 | marimba |

**Expected pronunciation rules** (confirm by ear, then add to `pronunciations.json`): Solidity, Vyper, Yul, uint256 → "you-int two fifty-six", keccak256 → "keck-ack", calldata → "call data", delegatecall → "delegate call", wei → "way", gwei → "gee-way", msg → "message", tx → "T X", EOA → "E O A", anvil, forge, chisel, Foundry, OpenZeppelin → "Open Zeppelin", ERC-20 → "E R C twenty", EIP → "E I P", UUPS → "U U P S", CEI → "C E I", TWAP → "tee-wap", MEV → "M E V", Ethernaut, Morpho, Aave → "ah-vay", Uniswap, mulDiv → "mul div".

## 2. Coverage map

| solidity.md section | Part |
|---|---|
| The big picture, Solidity vs Go/Rust | 1 |
| 1. Setup: Foundry | 2 |
| 2. Contract anatomy (Vault) | 3 |
| 2.1 Vocabulary, visibility, view/pure, `tx.origin` | 4 |
| 3.1 Selectors and calldata | 5 |
| 3.2 Events and logs | 6 |
| 3.3 MiniToken, approve/transferFrom | 7 |
| 3.3 Deposit-watcher gotchas | 8 |
| 4. Anvil, simulated reorg | 9 |
| 5. Errors, reverts, checked arithmetic | 10 |
| 6.1, 6.4, 6.5 Unit tests, cheatcodes, fork tests | 11 |
| 6.2–6.3 Fuzz and invariant tests | 12 |
| 7. Data locations, storage layout | 13 |
| 8.1 Reentrancy | 14 |
| 8.2 The other bug classes | 15 |
| 9. Inheritance, interfaces, OpenZeppelin | 16 |
| 10. delegatecall, proxies, upgrades | 17 |
| 11. Reading real contracts, audit on-ramp | 18 |
| Self-check 1–8, interview questions 1–10, Glossary | Quiz questions across the parts |

## 3. The shorts

Card 1 is always the cover. The second-to-last card is the quiz (usually 3 questions) and the last is the recap.

### Part 1: solidity-why, "Is Solidity the language of blockchain?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | The language of contracts, not of chains. |
| 2 | A smart contract is a vending machine in a public square. | Anyone presses buttons; rules printed on the side; every press costs gas and leaves a receipt. |
| 3 | A contract is an account with code and storage. | It lives at an address; calls arrive as calldata. |
| 4 | Solidity writes the contracts on Ethereum and EVM chains. | Ethereum and its EVM L2s; Vyper is the other contract language. |
| 5 | The chains themselves are written in other languages. | Clients: Go, Rust, C#, Java (ethereum.org client list). Solana programs: Rust. Sui and Aptos: Move. |
| 6 | Which language for which job? | Table: write contracts → Solidity; build infra that reads them → Go/Rust/TS plus reading Solidity; build the chain → Rust/Go. |
| 7 | Bugs cost money, not uptime. | Everything is public, callers are adversarial, mistakes are irreversible. |
| 8 | Small language, hard environment. | No floats, 256-bit integers, every opcode costs gas. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: [Intro to smart contracts](https://docs.soliditylang.org/en/v0.8.39/introduction-to-smart-contracts.html), [ethereum.org smart contracts](https://ethereum.org/en/developers/docs/smart-contracts/), [contract languages](https://ethereum.org/en/developers/docs/smart-contracts/languages/), [EVM](https://ethereum.org/en/developers/docs/evm/), [nodes and clients](https://ethereum.org/en/developers/docs/nodes-and-clients/), [Layer 2](https://ethereum.org/en/layer-2/), [Solana programs](https://solana.com/docs/programs), [Sui Move](https://docs.sui.io/concepts/sui-move-concepts), [Aptos smart contracts](https://aptos.dev/build/smart-contracts).

### Part 2: solidity-foundry, "What is Foundry?" (9 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Four tools, one workshop. |
| 2 | Foundry is a workshop. | forge the workbench, cast the multimeter, anvil the test bench chain, chisel the scratch pad. |
| 3 | Tests are written in Solidity. | Foundry vs Hardhat (TypeScript tests). |
| 4 | One installer, then a project. | foundryup, forge init, the folder layout (src, test, script, lib). |
| 5 | Pin the compiler. | `solc = "0.8.39"` in foundry.toml: reproducible builds. |
| 6 | forge build and forge test. | Real test output with PASS lines. |
| 7 | Read a trace with more v's. | `-vvvv` shows the full call trace. |
| 8 | Quick check | 3 questions |
| 9 | Recap | |

Sources: [Foundry installation](https://getfoundry.sh/introduction/installation), [getting started](https://getfoundry.sh/introduction/getting-started), [forge](https://getfoundry.sh/forge/overview), [cast](https://getfoundry.sh/cast/overview), [anvil](https://getfoundry.sh/anvil/overview), [chisel](https://getfoundry.sh/chisel/overview), [forge testing](https://getfoundry.sh/forge/testing), [Hardhat docs](https://hardhat.org/docs).

### Part 3: solidity-anatomy, "What is inside a smart contract?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A struct saved to a database after every call. |
| 2 | State variables live in storage. | They survive between calls; writing them costs gas. |
| 3 | A mapping has every key. | Default zero; no length, cannot iterate. |
| 4 | The message sender is the caller. | Passed in for you, like an authenticated user. |
| 5 | Payable functions accept ETH. | Message value in wei; non-payable functions reject ETH. |
| 6 | Modifiers wrap a function. | The underscore is where the body runs: onlyOwner, whenNotPaused. |
| 7 | The constructor runs once. | Immutable values are baked into the code. |
| 8 | receive catches plain ETH. | fallback catches unknown calls. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: [Structure of a contract](https://docs.soliditylang.org/en/v0.8.39/structure-of-a-contract.html), [Contracts: state mutability, receive, fallback](https://docs.soliditylang.org/en/v0.8.39/contracts.html#functions), [function modifiers](https://docs.soliditylang.org/en/v0.8.39/contracts.html#function-modifiers), [constant and immutable](https://docs.soliditylang.org/en/v0.8.39/contracts.html#constant-and-immutable-state-variables), [mapping types](https://docs.soliditylang.org/en/v0.8.39/types.html#mapping-types), [units and global variables](https://docs.soliditylang.org/en/v0.8.39/units-and-global-variables.html).

### Part 4: solidity-visibility, "Who can call a Solidity function?" (9 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Four keywords decide who may press the button. |
| 2 | external, public, internal, private. | The visibility table. |
| 3 | public variables get a free getter. | The compiler writes the read function. |
| 4 | view reads, pure does not touch state. | Calling them off-chain with eth_call costs nothing. |
| 5 | Private is not secret. | Anyone can read any storage slot. |
| 6 | Never authorise with tx.origin. | The phishing contract acts as the owner. |
| 7 | Use the message sender. | The immediate caller, EOA or contract. |
| 8 | Quick check | Self-check 8 plus 2 more |
| 9 | Recap | |

Sources: [Visibility and getters](https://docs.soliditylang.org/en/v0.8.39/contracts.html#visibility-and-getters), [view and pure](https://docs.soliditylang.org/en/v0.8.39/contracts.html#state-mutability), [security considerations: tx.origin, private information](https://docs.soliditylang.org/en/v0.8.39/security-considerations.html), [JSON-RPC eth_call](https://ethereum.org/en/developers/docs/apis/json-rpc/).

### Part 5: solidity-selectors, "How does a contract know which function you called?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Order by item code. |
| 2 | The ABI is a menu with item codes. | The contract reads the code and jumps to the dish. |
| 3 | A selector is 4 bytes of a hash. | keccak256 of the signature, no spaces, no names. |
| 4 | transfer is a9059cbb. | Real `cast sig` output. |
| 5 | Arguments follow in 32-byte words. | Address left-padded, amount big-endian. |
| 6 | Calldata, byte by byte. | The real transfer calldata split into three rows. |
| 7 | Dynamic types use an offset and a length. | strings, bytes, arrays. |
| 8 | Custom errors are encoded the same way. | Selector plus arguments. |
| 9 | Quick check | Self-check 1 plus 2 more |
| 10 | Recap | |

Sources: [ABI specification](https://docs.soliditylang.org/en/v0.8.39/abi-spec.html), [errors and the revert statement](https://docs.soliditylang.org/en/v0.8.39/contracts.html#errors), [cast](https://getfoundry.sh/cast/overview).

### Part 6: solidity-events, "What is an event log?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Receipts printed for the public. |
| 2 | Events are public receipts. | Contracts cannot read them back; everyone outside can. |
| 3 | A log has an address, topics and data. | The tree diagram. |
| 4 | Topic zero is the event's signature hash. | ddf252ad… for Transfer. |
| 5 | Indexed fields become topics. | Up to three in a normal event; filterable. |
| 6 | Other fields go in data. | ABI-encoded, not filterable. |
| 7 | An indexed string is stored as its hash. | You cannot read the text back. |
| 8 | Indexers filter logs, not contracts. | eth_getLogs by address and topic (sequence diagram). |
| 9 | Quick check | Self-check 2, interview 10, plus 1 |
| 10 | Recap | |

Sources: [Events](https://docs.soliditylang.org/en/v0.8.39/contracts.html#events), [ABI spec: events](https://docs.soliditylang.org/en/v0.8.39/abi-spec.html#events), [JSON-RPC eth_getLogs](https://ethereum.org/en/developers/docs/apis/json-rpc/).

### Part 7: solidity-erc20, "What is an ERC-20 token?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A token is a balance table plus rules. |
| 2 | ERC-20 is a shared interface. | Six functions, two events. |
| 3 | Balances are a mapping. | Address to amount. |
| 4 | transfer moves and emits. | Check, subtract, add, emit Transfer. |
| 5 | Amounts are whole numbers in the smallest unit. | 18 decimals; USDC uses 6. |
| 6 | A mint is a transfer from address zero. | The constructor's Transfer event. |
| 7 | approve, then transferFrom. | The allowance pattern every DEX uses (diagram). |
| 8 | Infinite approval is a convention. | Max uint means "never decrease". |
| 9 | Quick check | 3 questions |
| 10 | Recap | "In production, inherit OpenZeppelin's ERC20." |

Sources: [EIP-20](https://eips.ethereum.org/EIPS/eip-20), [ethereum.org ERC-20](https://ethereum.org/en/developers/docs/standards/tokens/erc-20/), [OpenZeppelin ERC20 guide](https://docs.openzeppelin.com/contracts/5.x/erc20), [OpenZeppelin ERC20 API](https://docs.openzeppelin.com/contracts/5.x/api/token/erc20).

### Part 8: solidity-deposits, "Why can't you trust a Transfer event?" (9 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | The token writes its own receipts. |
| 2 | The event is emitted by the token's own code. | A fake token can emit fake events: allowlist addresses. |
| 3 | Fee-on-transfer and rebasing tokens. | The event's value may not match the balance change. |
| 4 | Mints and burns are not deposits. | From zero, to zero. |
| 5 | ETH sent by a contract emits no event. | Use traces or the receiver's events. |
| 6 | A reorg can remove the event. | Wait for confirmations; key by tx hash and log index. |
| 7 | Some old tokens return nothing. | Why contracts use SafeERC20. |
| 8 | Quick check | Interview 7 plus 2 |
| 9 | Recap | |

Sources: [EIP-20](https://eips.ethereum.org/EIPS/eip-20), [OpenZeppelin SafeERC20](https://docs.openzeppelin.com/contracts/5.x/api/token/erc20), [OpenZeppelin ERC20 guide](https://docs.openzeppelin.com/contracts/5.x/erc20), [JSON-RPC](https://ethereum.org/en/developers/docs/apis/json-rpc/), [proof of stake: finality](https://ethereum.org/en/developers/docs/consensus-mechanisms/pos/).

### Part 9: solidity-anvil, "How do you fake a reorg on your laptop?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A flight simulator for your indexer. |
| 2 | Anvil is a local Ethereum node. | Ten funded dev accounts; normal JSON-RPC. |
| 3 | Deploy a token in block 1. | forge create (real output). |
| 4 | Send a deposit in block 2. | cast send, then cast logs. |
| 5 | Snapshot before, revert after. | evm_snapshot and evm_revert. |
| 6 | Mine a different block 2. | Same height, new hash: a reorg (diagram with both hashes from the run). |
| 7 | The deposit is gone. | Balance back to zero; the indexer must mark it orphaned. |
| 8 | Anvil has no real finality. | The finalized tag stays behind; test finality elsewhere. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: [anvil overview](https://getfoundry.sh/anvil/overview), [anvil reference](https://getfoundry.sh/anvil/reference), [state snapshots cheatcode](https://getfoundry.sh/reference/cheatcodes/state-snapshots), [cast](https://getfoundry.sh/cast/overview), [JSON-RPC block tags](https://ethereum.org/en/developers/docs/apis/json-rpc/). Builder runs its own anvil on its own port.

### Part 10: solidity-reverts, "What happens when a contract reverts?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Cancel the order, refund everything. |
| 2 | A revert undoes every change of the call. | Only the gas spent is kept. |
| 3 | Custom errors over strings. | Encoded like a function call; cheaper and testable. |
| 4 | require, assert, revert. | Inputs vs "can never happen". |
| 5 | Arithmetic checks itself since 0.8. | Overflow reverts. |
| 6 | unchecked only after a proof. | The MiniToken subtract after the balance check. |
| 7 | Low-level calls do not revert. | They return false: check the bool. |
| 8 | try and catch for external calls. | Handle a failing oracle without failing yourself. |
| 9 | Quick check | Self-check 5, interview 8, plus 1 |
| 10 | Recap | |

Sources: [Error handling: assert, require, revert](https://docs.soliditylang.org/en/v0.8.39/control-structures.html#error-handling-assert-require-revert-and-exceptions), [try/catch](https://docs.soliditylang.org/en/v0.8.39/control-structures.html#try-catch), [custom errors](https://docs.soliditylang.org/en/v0.8.39/contracts.html#errors), [checked or unchecked arithmetic](https://docs.soliditylang.org/en/v0.8.39/control-structures.html#checked-or-unchecked-arithmetic), [0.8.0 breaking changes](https://docs.soliditylang.org/en/v0.8.39/080-breaking-changes.html), [security considerations](https://docs.soliditylang.org/en/v0.8.39/security-considerations.html).

### Part 11: solidity-testing, "How do you test a smart contract?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Check each dish. |
| 2 | A test is a Solidity contract. | setUp runs before each test; test functions start with test. |
| 3 | Cheatcodes control the world. | prank, deal, warp, roll. |
| 4 | Assert the state after a call. | Deposit, then check balances. |
| 5 | Expect the exact revert. | expectRevert with the custom error and its arguments. |
| 6 | Expect the event. | expectEmit, then emit the expected copy. |
| 7 | prank applies to the next call, even a hidden one. | The real failure output from the pitfall. |
| 8 | Fork tests run against real chain state. | Pin a block number; act as a real holder. |
| 9 | The commands you will use. | test, match, -vvvv, gas-report, coverage, fmt. |
| 10 | Quick check | Self-check 7 plus 2 |
| 11 | Recap | |

Sources: [forge testing](https://getfoundry.sh/forge/testing), [cheatcodes overview](https://getfoundry.sh/reference/cheatcodes/overview), [prank](https://getfoundry.sh/reference/cheatcodes/prank), [expectRevert](https://getfoundry.sh/reference/cheatcodes/expect-revert), [expectEmit](https://getfoundry.sh/reference/cheatcodes/expect-emit), [deal](https://getfoundry.sh/reference/cheatcodes/deal), [fork testing](https://getfoundry.sh/guides/fork-testing), [ethereum.org testing](https://ethereum.org/en/developers/docs/smart-contracts/testing/).

### Part 12: solidity-invariants, "What is an invariant test?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A health inspector after every random day. |
| 2 | Fuzz tests take parameters. | Forge runs them 256 times by default with random inputs. |
| 3 | Shrinking finds the smallest failure. | |
| 4 | bound beats assume. | assume throws inputs away; bound clamps them. |
| 5 | An invariant must hold after any sequence. | "The vault holds exactly what it owes." |
| 6 | A handler keeps the calls valid. | Without it, random withdraws just revert. |
| 7 | The Vault invariant. | Two assertions (code). |
| 8 | 128,000 random calls, zero failures. | Real run output. |
| 9 | Quick check | Interview 6 plus 2 |
| 10 | Recap | |

Sources: [fuzz testing](https://getfoundry.sh/forge/fuzz-testing), [invariant testing](https://getfoundry.sh/forge/invariant-testing), [invariant testing guide](https://getfoundry.sh/guides/invariant-testing), [assume](https://getfoundry.sh/reference/cheatcodes/assume), [testing config](https://getfoundry.sh/config/testing).

### Part 13: solidity-storage, "Where does a contract keep its data?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | A bank vault, a desk and a paper order. |
| 2 | Storage, memory, calldata. | Vault, desk, paper order. |
| 3 | Transient storage lasts one transaction. | EIP-1153; reentrancy locks. |
| 4 | Storage is numbered 32-byte slots. | Declaration order from slot 0. |
| 5 | The Vault's real layout. | forge inspect output; small types pack. |
| 6 | Immutable values are not in storage. | owner is missing from the layout. |
| 7 | A mapping value lives at a hashed slot. | keccak of key and slot (address key; real cast index output). |
| 8 | Gas habits. | Cache reads, calldata parameters, pack, no unbounded loops. |
| 9 | Quick check | Self-check 3 and 4 plus 1 |
| 10 | Recap | |

Sources: [Data location](https://docs.soliditylang.org/en/v0.8.39/types.html#data-location), [Layout of state variables in storage](https://docs.soliditylang.org/en/v0.8.39/internals/layout_in_storage.html), [transient storage](https://docs.soliditylang.org/en/v0.8.39/contracts.html#transient-storage), [EIP-1153](https://eips.ethereum.org/EIPS/eip-1153), [immutable](https://docs.soliditylang.org/en/v0.8.39/contracts.html#constant-and-immutable-state-variables), [evm.codes](https://www.evm.codes/), [ethereum.org gas](https://ethereum.org/en/developers/docs/gas/).

### Part 14: solidity-reentrancy, "How does a reentrancy attack work?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Paid twice before the books were updated. |
| 2 | A contract can call you back mid-function. | The vending machine whose customer reaches back in. |
| 3 | The bug: send first, update later. | BadBank withdraw (code, bad line in coral). |
| 4 | The attacker's receive calls withdraw again. | Attacker code. |
| 5 | The loop drains the bank. | Sequence diagram. |
| 6 | Deposit one ETH, leave with six. | Real test result. |
| 7 | Fix one: checks, effects, interactions. | The Vault's withdraw order. |
| 8 | Fix two: a reentrancy guard. | ReentrancyGuard, or the transient version. Watch cross-function and read-only reentrancy. |
| 9 | Quick check | Interview 2 plus 2 |
| 10 | Recap | |

Sources: [Security considerations: reentrancy](https://docs.soliditylang.org/en/v0.8.39/security-considerations.html#reentrancy), [Checks-Effects-Interactions](https://docs.soliditylang.org/en/v0.8.39/security-considerations.html#use-the-checks-effects-interactions-pattern), [OpenZeppelin ReentrancyGuard](https://docs.openzeppelin.com/contracts/5.x/api/utils), [ethereum.org security](https://ethereum.org/en/developers/docs/smart-contracts/security/), [Ethernaut](https://ethernaut.openzeppelin.com/).

### Part 15: solidity-bugs, "What breaks smart contracts?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Public blueprints, unlimited practice runs. |
| 2 | Assume the worst caller. | Worst order, worst arguments. |
| 3 | Missing access control. | mint, initialize or setOracle callable by anyone. |
| 4 | Spot prices can be moved. | Oracle manipulation; use robust oracles, TWAPs, sanity bounds. |
| 5 | Flash loans give anyone a fortune for one transaction. | Any accounting bug becomes exploitable at scale. |
| 6 | Round against the user. | Multiply before dividing; mulDiv with rounding. |
| 7 | Signatures can be replayed. | EIP-712 domain, nonces, deadlines. |
| 8 | Loops can lock a contract. | Unbounded loops; pull payments. |
| 9 | Most exploits are logic, not syntax. | Wrong assumptions about who, what price, what order. |
| 10 | Quick check | Interview 9 plus 2 |
| 11 | Recap | Practice: Ethernaut, Damn Vulnerable DeFi. |

Sources: [Security considerations](https://docs.soliditylang.org/en/v0.8.39/security-considerations.html), [ethereum.org security](https://ethereum.org/en/developers/docs/smart-contracts/security/), [EIP-3156 flash loans](https://eips.ethereum.org/EIPS/eip-3156), [EIP-712](https://eips.ethereum.org/EIPS/eip-712), [EIP-155](https://eips.ethereum.org/EIPS/eip-155), [Uniswap oracle](https://docs.uniswap.org/concepts/protocol/oracle), [Chainlink data feeds](https://docs.chain.link/data-feeds), [OpenZeppelin utils: Math](https://docs.openzeppelin.com/contracts/5.x/api/utils), [Damn Vulnerable DeFi](https://www.damnvulnerabledefi.xyz/).

### Part 16: solidity-openzeppelin, "Why build on OpenZeppelin?" (10 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Nobody machines their own bolts. |
| 2 | OpenZeppelin is the standard parts catalogue. | Audited tokens, access control, pausing, upgrades, math. |
| 3 | An interface lets you call any contract. | IERC20 at an address. |
| 4 | Inheritance with virtual and override. | Two parents: name both; super calls the next. |
| 5 | Libraries have no storage. | Math, SafeERC20. |
| 6 | An allowlist token in one screen. | ERC20, Pausable, AccessControl (code). |
| 7 | Every transfer goes through one hook. | `_update` in v5; v4's hooks are gone. |
| 8 | Roles, and who holds the admin role. | Multisig or timelock, never one key. |
| 9 | Quick check | 3 questions |
| 10 | Recap | |

Sources: [Inheritance](https://docs.soliditylang.org/en/v0.8.39/contracts.html#inheritance), [interfaces](https://docs.soliditylang.org/en/v0.8.39/contracts.html#interfaces), [libraries](https://docs.soliditylang.org/en/v0.8.39/contracts.html#libraries), [OpenZeppelin Contracts 5.x](https://docs.openzeppelin.com/contracts/5.x/), [extending contracts](https://docs.openzeppelin.com/contracts/5.x/extending-contracts), [access control](https://docs.openzeppelin.com/contracts/5.x/access-control), [ERC20 API](https://docs.openzeppelin.com/contracts/5.x/api/token/erc20), [OpenZeppelin Contracts v5.7.0](https://github.com/OpenZeppelin/openzeppelin-contracts/releases/tag/v5.7.0).

### Part 17: solidity-proxies, "How do you upgrade an immutable contract?" (11 cards)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Same house, new contractor. |
| 2 | delegatecall runs their code in your house. | Your storage, your caller. |
| 3 | A proxy keeps the storage and forwards calls. | ToyProxy (code). |
| 4 | Storage changed in the proxy, not the logic. | Real test result: 42 and 0. |
| 5 | Slots are found by position, not name. | A storage collision. |
| 6 | ERC-1967 hides the implementation address. | A hashed slot far from normal variables. |
| 7 | Transparent, UUPS, beacon. | Where the upgrade function lives. |
| 8 | Initializers replace constructors. | Lock the logic contract. |
| 9 | Only append new variables. | Namespaced storage (ERC-7201). |
| 10 | Quick check | Interview 5 plus 2 |
| 11 | Recap | First question for any protocol: who can upgrade it, and how fast? |

Sources: [delegatecall and libraries](https://docs.soliditylang.org/en/v0.8.39/introduction-to-smart-contracts.html#delegatecall-and-libraries), [EIP-1967](https://eips.ethereum.org/EIPS/eip-1967), [EIP-1822](https://eips.ethereum.org/EIPS/eip-1822), [EIP-2535](https://eips.ethereum.org/EIPS/eip-2535), [EIP-7201](https://eips.ethereum.org/EIPS/eip-7201), [OpenZeppelin upgradeable](https://docs.openzeppelin.com/contracts/5.x/upgradeable), [OpenZeppelin proxy API](https://docs.openzeppelin.com/contracts/5.x/api/proxy), [ethereum.org upgrading](https://ethereum.org/en/developers/docs/smart-contracts/upgrading/).

### Part 18: solidity-read-contracts, "How do you read real DeFi code?" (10 cards, finale)
| # | Title | The one idea |
|---|---|---|
| 1 | Cover | Follow the money and the permissions. |
| 2 | Four codebases worth reading. | OpenZeppelin, Morpho Blue, Uniswap v4, Aave v3. |
| 3 | Start with the docs. | Actors and money flows. |
| 4 | List every public function. | Mark the ones that move funds or change permissions. |
| 5 | Ask four questions per function. | Who may call, what it checks, what it changes, what it calls (in which order). |
| 6 | Read the invariant tests. | What the authors think must always hold. |
| 7 | Read the audit reports. | Which findings were fixed, and how. |
| 8 | Practice, then audit contests. | Ethernaut, Damn Vulnerable DeFi, then Code4rena or Cantina. |
| 9 | Quick check | 3 questions |
| 10 | Recap | Series finale: what the 18 parts covered. |

Sources: [OpenZeppelin Contracts repo](https://github.com/OpenZeppelin/openzeppelin-contracts), [Morpho Blue](https://github.com/morpho-org/morpho-blue) ([Morpho.sol](https://github.com/morpho-org/morpho-blue/blob/main/src/Morpho.sol)), [Uniswap v4-core](https://github.com/Uniswap/v4-core) ([PoolManager.sol](https://github.com/Uniswap/v4-core/blob/main/src/PoolManager.sol)), [Aave v3 origin](https://github.com/aave-dao/aave-v3-origin) ([Pool.sol](https://github.com/aave-dao/aave-v3-origin/blob/main/src/contracts/protocol/pool/Pool.sol)), [Ethernaut](https://ethernaut.openzeppelin.com/), [Damn Vulnerable DeFi](https://www.damnvulnerabledefi.xyz/), [Code4rena](https://code4rena.com/), [Cantina](https://cantina.xyz/).

## 4. What changed during the build

Builders checked every card against its sources and dropped what they could not support. The main changes from the tables above:
- Part 7: "USDC uses 6 decimals" dropped (no source); "every DEX" narrowed to Uniswap; infinite approval credited to OpenZeppelin, not EIP-20.
- Part 8: fee-on-transfer and rebasing reworded to "less arrives than was sent" and "balances change with no event" (weird-erc20).
- Part 12: forge 1.4.1 did not shrink a stateless fuzz input, so shrinking is shown on an invariant sequence (4 calls to 2).
- Part 15 and the series: no "most exploits" claims.
- Part 17: "multisig plus timelock is the norm" and "UUPS upgrades stop for good" dropped; diamonds left out.
- Part 18: **Code4rena has closed** (its homepage, 2026-12-10); its past reports stay online, and Cantina is the example for competitions. Morpho Blue has no invariant-test folder, so Aave's suite is named instead.

## 5. Production sequence

| Step | What | Gate |
|---|---|---|
| A | Register the `solidity` playlist | Build passes |
| B | **Batch 1, reading contracts:** parts 1–9, built in parallel | Every card screenshot clean, snippets compiled, outputs from real runs |
| C | **Batch 2, writing them safely:** parts 10–18 | Same |
| D | Pronunciation rules, narration, build, `check-site.py`, share images (`npm run og:shorts`), publish to main | Build and checks pass |

Tooling (2026-12-09): Foundry forge/cast/anvil 1.4.1 (`~/.foundry/bin`), solc 0.8.39, OpenZeppelin Contracts v5.7.0, forge-std, `.venv-tts` with Kokoro, ffmpeg, espeak-ng.
