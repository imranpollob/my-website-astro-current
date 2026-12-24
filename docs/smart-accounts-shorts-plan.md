# Wallets and Smart Accounts series: plan (2026-12-24)

A new playlist, **Wallets and Smart Accounts** (id `smart-accounts`, slug prefix `aa-`), of 8 parts. It covers account abstraction on Ethereum: contracts that sign, ERC-4337, paymasters, session keys, EIP-7702 and recovery.

**Why it matters for the target roles.** Wallet and key-management roles had the highest pay midpoint (~$261K) in the 125 postings (2026-12-24), and Rain, Xsolla and Cronos name ERC-4337, EIP-712 and ERC-1271 directly. It is the user's differentiator: their AuthGuard-7702 paper (IEEE TPS 2026) is on EIP-7702. Supports weeks 8–9 of the focus-roles syllabus.

**What already exists, and must not be retaught:**
- `solidity-signatures`: ecrecover, replay, EIP-712 domains, permit, malleability.
- `solidity-proxies`: delegatecall, storage slots, ERC-1967, initializers.
- `solidity-reentrancy`, `solidity-invariants`, `solidity-testing`.
- `bc-key-custody`: hot/cold, multisig, Shamir, threshold signing, one card on a smart wallet swapping a lost key.
- `cr-curves`: P-256 and the P256VERIFY precompile (EIP-7951).
- `sd-signing-service`, `sd-wallet-backend`.

## Series rules
Same as the Distributed Systems plan (`docs/distributed-systems-shorts-plan.md`), with these changes:
- **Builder's view.** Each part is about what a wallet or wallet-backend engineer must build or check. The running example is the exchange's consumer wallet app and its backend (bundler client, sponsorship service, recovery service).
- **Cast.** Alice is the wallet user, Bob a merchant or an app, Mallory the attacker (only where shown).
- **Code via Foundry.** Sims are Foundry projects using OpenZeppelin Contracts 5.7 (`account/Account.sol`, `account/paymaster`, `account/utils/EIP7702Utils.sol`, `ERC4337Utils.sol`, `utils/cryptography/SignatureChecker.sol`, `WebAuthn.sol`). Before building, the lead installs the reference EntryPoint (eth-infinitism `account-abstraction`, a pinned v0.8 tag) into `~/.cache/sol-libs`. EIP-7702 uses forge's delegation cheatcodes at the Prague hardfork. Card code is shortened from tested code, never invented.
- **Standards.** Cite the EIP or ERC text for every rule. ERC-7562 (validation rules) and ERC-7579 (modules) are labelled with their status at the time of writing. Don't cite the user's own paper unless the user asks.
- Tags `[ethereum, wallets, interviews, blockchain]`. `draft: false`.

## Final order and dates
Three a day after Solana for Backend Engineers: 2027-01-13 18:00 to 2027-01-16 06:00 UTC.

| Part | Slug | Title | Worked example | Date (UTC) | Music |
|---|---|---|---|---|---|
| 1 | aa-why | Why is an Ethereum account just one key? | A customer who lost a key, a business that needs two approvals | 01-13 18:00 | zen-lullaby-gears |
| 2 | aa-contract-signatures | How can a contract sign a message? | Signing in to an app with a smart wallet | 01-14 06:00 | deep-house |
| 3 | aa-erc4337 | How does a smart account send a transaction? | Alice's first UserOperation, end to end | 01-14 12:00 | focus |
| 4 | aa-validation-rules | Why must validation be cheap and predictable? | A bundler losing gas to Mallory | 01-14 18:00 | lofi-house |
| 5 | aa-paymasters | Who pays the gas when the user has none? | The app sponsoring a new user's first swap | 01-15 06:00 | marimba |
| 6 | aa-session-keys | How do you give an app a limited key? | A trading bot with a capped, expiring key | 01-15 12:00 | chillhop |
| 7 | aa-eip7702 | How can an ordinary account borrow smart-account code? | The wallet upgrading users' existing accounts | 01-15 18:00 | acoustic |
| 8 | aa-recovery | How do you recover a wallet without a seed phrase? | Guardians, passkeys and a cancel window | 01-16 06:00 | space-star-sequencer |

### Part 1: aa-why, "Why is an Ethereum account just one key?"
**Teach.** An externally owned account (EOA) is one secp256k1 key: lose it and the funds are gone; leak it and they're stolen. It can't set limits, require two approvals, batch calls or pay gas in anything but ether. Contracts can hold rules, but can't start a transaction. **Account abstraction** makes the account itself a contract that decides what a valid signature and a valid action are.
**Worked example.** Alice loses her phone; her EOA can't be recovered. A small business wants two people to approve any payment over a limit; an EOA can't enforce that.
**Animate.** An EOA as one lock on a vault; the key lost and the vault sealed; a contract account with a rule panel (limits, two approvals, recovery) but no "send" button, then the paths later parts add.
**Sim.** Foundry: an EOA transfer; a minimal contract wallet that enforces a limit but needs an outside caller. Assert both behaviours.
**Links.** The Blockchain shorts on keys and addresses and on key custody. The Solidity short on signatures.
**Sources.** ethereum.org accounts and account abstraction pages; ERC-4337 motivation.

### Part 2: aa-contract-signatures, "How can a contract sign a message?"
**Teach.** A contract has no private key, so it can't produce an ECDSA signature. **ERC-1271** lets a verifier ask the contract: `isValidSignature(hash, signature)` returns a magic value when the account approves. Verifiers must use a checker that tries ecrecover for EOAs and ERC-1271 for contracts. Bind the account address in the signed data, or one owner's signature can be replayed across several of their accounts.
**Worked example.** Sign-in with Ethereum: the app's backend verifies Alice's sign-in. It works for an EOA, fails for her smart wallet with ecrecover only, and works with an ERC-1271 check.
**Animate.** A verifier asking the contract "is this yours?"; the magic value returned; an ecrecover-only backend rejecting a valid smart-wallet sign-in; one signature replayed across two of Bob's accounts, and the fix.
**Sim.** Foundry with OZ `SignatureChecker`: EOA and contract signatures both verify; an ecrecover-only verifier fails on the contract; the cross-account replay passes without the address bound and fails with it.
**Links.** Part 1. The Solidity short on signatures (EIP-712).
**Sources.** ERC-1271; EIP-4361 (Sign-In with Ethereum); OpenZeppelin SignatureChecker docs.

### Part 3: aa-erc4337, "How does a smart account send a transaction?"
**Teach.** ERC-4337 adds a layer on top of normal transactions. Alice's wallet signs a **UserOperation**. **Bundlers** collect UserOperations from an alternative mempool and submit them in one transaction to the **EntryPoint** contract. The EntryPoint first calls each account to **validate** (signature, nonce, pay prefund), then to **execute**. A new account can be deployed on first use by a **factory**, at an address known in advance (CREATE2).
**Worked example.** Alice's first action: her account address is computed before it exists, a UserOperation deploys it and makes a payment in one go; the bundler is repaid from the account's prefund.
**Animate.** UserOperation fields filling in; bundler gathering several; EntryPoint's two loops, validate then execute; a counterfactual address lighting up when the factory deploys it.
**Sim.** Foundry with the pinned EntryPoint v0.8 and an OZ `Account`: deploy via factory at the predicted address, run a UserOperation through `handleOps`, assert the payment and the prefund accounting.
**Links.** Parts 1 and 2. The Blockchain short on a transaction's life. The Solidity short on deployment (CREATE2).
**Sources.** ERC-4337 text; eth-infinitism EntryPoint source (pinned tag).

### Part 4: aa-validation-rules, "Why must validation be cheap and predictable?"
**Teach.** A bundler simulates validation before including a UserOperation. If validation could read state that changes later, Mallory could make many operations pass simulation and fail on chain, and the bundler pays the gas. So validation is restricted: limited storage access (mostly the account's own), no environment opcodes like timestamp-dependent logic, and a **reputation** system with staking for shared entities like factories and paymasters (ERC-7562).
**Worked example.** Mallory floods a bundler with operations whose validation reads a flag she flips after simulation; the bundler's bundle reverts and it loses gas. The rules stop it.
**Animate.** Simulation green, on-chain red, with the bundler's gas draining; the rule set as a fence around validation; a paymaster's reputation score dropping and it being throttled.
**Sim.** Python toy bundler: operations whose validation depends on mutable shared state fail on inclusion; with the storage rule enforced, none do. Assert the loss counts.
**Links.** Part 3. Distributed Systems: backpressure. System Design: block building (simulate before you include).
**Sources.** ERC-7562 (status at the time of writing); ERC-4337 security considerations.

### Part 5: aa-paymasters, "Who pays the gas when the user has none?"
**Teach.** A **paymaster** is a contract that agrees to pay a UserOperation's gas. It holds a deposit in the EntryPoint, approves in a validation step, and can settle after execution (postOp). A **verifying paymaster** pays when an off-chain service signed the sponsorship; an **ERC-20 paymaster** takes tokens in exchange, which needs a price and a way to handle a failed charge.
**Worked example.** The app sponsors a new user's first swap. Its backend signs sponsorships with a budget per user and per day; without limits, Mallory drains the deposit with thousands of fake accounts.
**Animate.** Gas bill routed from Alice to the paymaster's deposit; the backend's signature stamp; a deposit gauge draining under a fake-account flood, then a per-user cap holding it.
**Sim.** Foundry with OZ's paymaster contracts and the pinned EntryPoint: a sponsored operation succeeds; an unsigned one is rejected; the deposit falls by the gas used. Python toy for the drain with and without caps.
**Links.** Parts 3 and 4. System Design: rate limiting.
**Sources.** ERC-4337 (paymaster section); OpenZeppelin paymaster docs.

### Part 6: aa-session-keys, "How do you give an app a limited key?"
**Teach.** A **session key** is an extra key the account accepts only within rules: allowed targets and functions, a spend cap, an expiry. Modular accounts install validators, executors and hooks as modules (ERC-7579). The account owner can revoke at any time. A leaked session key can do only what its rules allow.
**Worked example.** Alice gives a trading bot a key that may only call the exchange contract, up to 100 USDC a day, for a week. The bot's server is breached; Mallory can't move more than the cap, and Alice revokes it.
**Animate.** A main key and a small key with a rule card; calls passing and bouncing at the rule check; a breach capped at the limit; revoke turning the key grey.
**Sim.** Foundry: an account with a session-key validator enforcing target, cap and expiry; assert allowed and refused calls, and the cap after many calls.
**Links.** Parts 3 and 5. The System Design short on signing services (policy). Cryptography: keystores.
**Sources.** ERC-7579 (status at the time of writing); OpenZeppelin account modules docs.

### Part 7: aa-eip7702, "How can an ordinary account borrow smart-account code?"
**Teach.** EIP-7702 (live since the Pectra upgrade) adds a transaction type in which an EOA signs an **authorization** (chain ID, contract address, nonce). The EOA's code becomes a pointer to that contract, so calls to the EOA run the contract's code with the EOA's storage. The original key still has full control. Risks: signing a delegation to a malicious contract hands over the account; an authorization with chain ID 0 is valid on every chain; switching delegates can leave old storage behind; an uninitialised delegate can be set up by someone else first.
**Worked example.** The wallet offers users batching and sponsored gas by delegating their existing EOAs to an audited account contract. It must check what the user signs, initialise in the same transaction, and use a storage layout that survives a later switch.
**Animate.** An EOA gaining a code pointer; a call running borrowed code on the EOA's own storage; a phishing authorization redirecting the pointer; an all-chains authorization lighting up on three chains.
**Sim.** Foundry at Prague with delegation cheatcodes: delegate, run a batched call, show the key still works, show a malicious delegate draining in a test, and that an initialise-in-same-tx flow can't be front-run.
**Links.** Parts 1, 3 and 6. The Solidity shorts on proxies (delegatecall and storage) and signatures.
**Sources.** EIP-7702 text; ethereum.org Pectra page; OpenZeppelin EIP7702Utils docs.

### Part 8: aa-recovery, "How do you recover a wallet without a seed phrase?"
**Teach.** A smart account can change its signer. **Social recovery**: guardians (friends, devices, a service) approve a new key, after a **delay** during which the owner can cancel. **Passkeys** sign with P-256 inside a phone's secure hardware, verified on chain through the P-256 precompile or WebAuthn checks. Multiple signers per account remove the single point of loss.
**Worked example.** Alice loses her phone: two of three guardians approve her new passkey, the change waits 48 hours, then applies. Mallory tries a fake recovery; Alice cancels it within the window.
**Animate.** Guardians' approvals collecting; a delay timer with a cancel button; a passkey signing inside the phone; Mallory's recovery cancelled before the timer ends.
**Sim.** Foundry: an account with guardian recovery and a delay; assert recovery after the delay, cancellation within it, and refusal with too few guardians. Verify a WebAuthn/P-256 signature with OZ against a published test vector.
**Links.** Parts 1 and 6. The Blockchain short on key custody. Cryptography: curves (P-256), secure hardware.
**Sources.** ERC-4337 docs on recovery; EIP-7951 (P256VERIFY); OpenZeppelin WebAuthn docs; a Vitalik Buterin post on social recovery (fetch).
