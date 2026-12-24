# Applied Cryptography series: plan (2026-12-23)

A new playlist, **Applied Cryptography** (id `cryptography`, slug prefix `cr-`), of 11 parts. It covers the cryptography a wallet, custody or exchange engineer uses every day: encrypting, authenticating, signing, storing keys and splitting them.

**Framing: building safe systems, not attack research.** Each attack shown (nonce reuse, timing) is there to explain a rule an engineer must follow. Math stays at the level of pictures and toy numbers; no proofs.

**Why it matters for the target roles.** Cryptography appears in 17 high and medium fit roles. Custody and exchanges are the largest hiring area in the tracker (427 roles), and their wallet, custody and signing teams use these ideas directly.

**What already exists, and must not be retaught:**
- `bc-hash-functions`: hash properties.
- `bc-keys-addresses`: private key to address, and weak randomness.
- `bc-hd-wallets`: seed words and derivation.
- `bc-key-custody`: hot and cold keys, multisig, Shamir sharing, a threshold-signing walk.
- `bc-bls`: signature aggregation.
- `bc-zero-knowledge`: proofs, including Schnorr nonce reuse in the identification protocol.
- `solidity-signatures`: replay, EIP-712, malleability on chain.
- `sd-signing-service`: signer policy design.
- `public-key-encryption` and `tls` (Web Security).
- `password-storage` and `secrets-management` (Identity).

This playlist fills what's between them. Where a part touches one of them, name it by topic and go further, never repeat.

## Series rules

These are the same as the Distributed Systems plan (`docs/distributed-systems-shorts-plan.md`), with these changes:

- **One idea per part, built from earlier parts.** General idea first, blockchain case second.
- **Shared cast.** Alice and Bob are users. Mallory is the attacker, and appears only where a part shows an attack. The exchange is "the exchange"; its services are the signer, the vault and the API.
- **Toy math only.** Group and curve math uses small numbers (a toy curve over a small prime, as in the Blockchain short on keys). Real parameter sizes are stated, never computed on a card.
- **Never invent a crypto fact.** Every claim about a scheme, standard or incident cites the RFC, NIST or BIP document, the paper, or the incident's own write-up. Incident details (dates, amounts, affected products) come only from the fetched source. Where a standard is still a draft (post-quantum signatures in Bitcoin and Ethereum), say "proposed" and "at the time of writing".
- **Sims verify against known-answer test vectors** wherever a standard publishes them (RFC 6979, RFC 8032, RFC 4231 for HMAC, the Ethereum keystore test vectors, BIP-340). Sims use the libraries in the shared sim environment, pycryptodome (AES-GCM, ChaCha20-Poly1305, HMAC, scrypt, PBKDF2, ECDSA on P-256 and secp256k1 with RFC 6979, Ed25519) and py-ecc (secp256k1), never hand-rolled crypto, except the toy-curve demos, which are labelled toys.
- **Interview focus without an interview line.** Tags: `[cryptography, interviews, blockchain]`. `draft: false`.

## Final order and dates

**Dates:** three a day after Linux and Performance, which ends 2027-01-07 12:00: 2027-01-07 18:00 to 2027-01-11 06:00 UTC.

| Part | Slug | Title | Blockchain worked example | Date (UTC) | Music |
|---|---|---|---|---|---|
| 1 | cr-authenticated-encryption | How do you encrypt data so nobody can change it? | An exchange's encrypted backup of a key share | 01-07 18:00 | deep-house |
| 2 | cr-macs | How does a server know a request came from you? | Signing an exchange API request with HMAC | 01-08 06:00 | focus |
| 3 | cr-keystores | How does a wallet lock a key with a password? | The Ethereum keystore file | 01-08 12:00 | lofi-house |
| 4 | cr-envelope-encryption | How do you protect a million secrets with one key? | A custody service's encrypted key shares and a KMS | 01-08 18:00 | marimba |
| 5 | cr-signature-schemes | ECDSA, Schnorr, EdDSA: why so many signatures? | Bitcoin, Taproot, Ethereum and Solana signatures | 01-09 06:00 | space-star-sequencer |
| 6 | cr-curves | Why does each chain pick its own curve? | secp256k1, ed25519, and passkeys on P-256 | 01-09 12:00 | zen-lullaby-gears |
| 7 | cr-nonce-reuse | How can one repeated number leak a private key? | Wallets that signed twice with the same nonce | 01-09 18:00 | acoustic |
| 8 | cr-constant-time | Why must crypto code take the same time every time? | A signer whose timing leaks its key | 01-10 06:00 | chillhop |
| 9 | cr-secure-hardware | What does secure hardware actually protect? | HSMs, secure enclaves and TEEs in custody | 01-10 12:00 | deep-house |
| 10 | cr-mpc-signing | How do servers sign without anyone holding the key? | MPC wallets: key generation, refresh, and their bugs | 01-10 18:00 | focus |
| 11 | cr-post-quantum | Will quantum computers break wallets? | Exposed public keys, and the proposed fixes | 01-11 06:00 | lofi-house |

### Part 1: cr-authenticated-encryption, "How do you encrypt data so nobody can change it?"

**Teach.** The Web Security short on public key encryption showed why systems use a fast shared-key cipher for the data. This part is about that shared-key step. Encryption alone hides data but doesn't stop changes. Flip bits in the ciphertext of a stream cipher, and the same bits flip in the plaintext. **Authenticated encryption** (AEAD: AES-GCM, ChaCha20-Poly1305) encrypts and adds a tag, so any change is detected and decryption fails. It needs a unique **nonce** per message under the same key; reusing one breaks it badly. Extra data can be bound without being encrypted (the "AD").

**Blockchain case.** The exchange backs up an encrypted key share. With encryption alone, Mallory, who can edit the backup but can't read it, flips bits and changes which wallet the restored share is labelled for. With AEAD, the edited backup fails to decrypt. Binding the wallet id as associated data stops a swap between two backups.

**Animate.** Plaintext through a stream cipher; a bit flipped in the ciphertext flipping the same bit in the plaintext. The same with a tag: the edit makes the tag check fail and a red stop. Two backups swapped, caught by the bound wallet id.

**Sim.** Using pycryptodome: show a bit flip passing through unauthenticated AES-CTR, and failing with AES-GCM. Assert against the published AES-GCM test vectors.

**Links.** The Web Security shorts on public key encryption and TLS. The Blockchain short on key custody.

**Sources.** NIST SP 800-38D (GCM). RFC 8439 (ChaCha20-Poly1305). RFC 5116 (AEAD interface).

### Part 2: cr-macs, "How does a server know a request came from you?"

**Teach.** A **MAC** is a tag computed from a message and a shared secret; only someone with the secret can produce it. **HMAC** builds one from a hash function. The naive hash(secret + message) is unsafe with SHA-256 because of **length extension**: anyone can extend the message and compute a valid tag. Signed requests also need a timestamp or nonce, so an old request can't be replayed, and tags must be compared in constant time (Part 8).

**Blockchain case.** An exchange's API asks clients to sign each request with an HMAC of the path, body and a nonce, using an API secret (Kraken documents this scheme; fetch its docs). Mallory, who sees a request on the network, can't change the amount, because the tag breaks, and can't resend it, because the nonce was used. Webhooks from a payment or custody provider are checked the same way.

**Animate.** A request card and a secret going into HMAC, a tag attached. Mallory changing the amount and the server's tag check failing. A naive hash tag being extended by Mallory, and passing. A replayed request bouncing off the used-nonce list.

**Sim.** HMAC-SHA256 checked against RFC 4231 test vectors. A toy server that verifies tag and nonce: assert tampered and replayed requests are rejected. Show length extension on a naive SHA-256 tag with a pure-Python demo, labelled.

**Links.** Part 1. The Blockchain short on hash functions. The Distributed Systems short on retries and idempotency (nonces).

**Sources.** RFC 2104 (HMAC). RFC 4231 (HMAC-SHA-2 test vectors). Kraken REST API docs on authentication (fetch). Stripe docs on webhook signatures (fetch).

### Part 3: cr-keystores, "How does a wallet lock a key with a password?"

**Teach.** Passwords are too weak to use as keys. A **key derivation function** (KDF) stretches a password into a key and is deliberately slow, so each guess costs the attacker too. scrypt and Argon2 are also memory-hard, which blunts GPU and custom-hardware guessing. A random **salt** makes the same password give a different key per file. The derived key then encrypts the secret and authenticates it (Part 1). The Identity short on password storage used the same slow-hash idea to check passwords. Here it makes a key.

**Blockchain case.** The Ethereum keystore file stores a private key encrypted under a password. It contains the KDF and its parameters (scrypt or PBKDF2), the salt, the cipher, the ciphertext and a MAC over the ciphertext. A wrong password fails the MAC check. Seed words in the Blockchain short on HD wallets are stretched with PBKDF2 too (BIP-39).

**Animate.** A password going into a slow KDF (a long grinding machine) with a salt, out comes a key. The key locking the private key into a file; each field of the keystore labelled. Mallory's guesses each taking the long grind; a fast hash beside it letting guesses fly.

**Sim.** Decrypt the published keystore test vectors with pycryptodome. Assert a wrong password fails the MAC check. Time a fast hash versus scrypt per guess.

**Links.** Parts 1 and 2. The Identity short on password storage. The Blockchain short on HD wallets.

**Sources.** Ethereum "Web3 Secret Storage Definition" (keystore format and test vectors, fetch the current location). RFC 7914 (scrypt). RFC 9106 (Argon2). BIP-39 (PBKDF2 for seeds).

### Part 4: cr-envelope-encryption, "How do you protect a million secrets with one key?"

**Teach.** Encrypting every secret directly with one master key means the master key touches everything, and rotating it means re-encrypting everything. **Envelope encryption** uses a fresh data key per secret, encrypts the data with it, then encrypts (wraps) the data key with a master key held in a **KMS** or HSM that never releases it. Rotation rewraps small data keys, not the data. Access to unwrap is logged and can be limited by policy.

**Blockchain case.** A custody service stores millions of encrypted key shares. Each share has its own data key, wrapped by a master key in a cloud KMS or an HSM. Stealing the database gives only wrapped keys. Rotating the master key adds a new key version but does not rewrap anything by itself (AWS and Google KMS docs); a separate job rewraps each data key under the new version without touching any share, and only then may the old version be destroyed. Unwrapping requires a call the KMS logs and can deny.

**Animate.** A letter (the share) in an envelope sealed with a small key; that small key in a second envelope sealed by the master key in a vault. A thief carrying off a box of double envelopes that open nothing. Rotation: only the outer envelopes swapped.

**Sim.** A toy KMS object holding a master key: wrap and unwrap data keys with AES-GCM, rotate the master, and assert every share still decrypts and the share ciphertexts didn't change.

**Links.** Parts 1 and 3. The Identity short on secrets management. The System Design short on signing services.

**Sources.** NIST SP 800-57 Part 1 (key management). AWS KMS docs, "Envelope encryption", as a named example. Google Cloud KMS docs on envelope encryption, as a second example.

### Part 5: cr-signature-schemes, "ECDSA, Schnorr, EdDSA: why so many signatures?"

**Teach.** All three prove that the holder of a private key approved a message, and differ in ways that matter to engineers:
- **ECDSA** is the oldest and most widely deployed. It needs a fresh secret nonce per signature, and each signature has a twin (malleability).
- **Schnorr** signatures are simpler and linear: signatures and keys can be added, which makes multi-party signing much easier (Part 10).
- **EdDSA** (Ed25519) derives the nonce from the key and message, so a bad random number can't leak the key. It is fast and hard to misuse.

**Blockchain case.**
- Bitcoin used ECDSA, and since Taproot also has Schnorr (BIP-340), so a 2-of-3 can look like one signature on chain.
- Ethereum accounts use ECDSA over secp256k1, with the signer recovered from the signature (the Solidity short on signatures).
- Solana uses Ed25519.

A wallet that supports all three chains holds three signing code paths.

**Animate.** Three signing machines side by side, each showing what goes in (key, message, random or derived nonce) and what comes out. Two Schnorr signatures adding into one; ECDSA refusing to. An ECDSA signature and its twin both verifying.

**Sim.** Sign and verify with each scheme using standard libraries. Assert against RFC 6979 (ECDSA deterministic), RFC 8032 (Ed25519) and BIP-340 test vectors. Show the ECDSA low-s twin verifying.

**Links.** The Blockchain shorts on keys and addresses, on BLS and on key custody. The Solidity short on signatures.

**Sources.** FIPS 186-5 (ECDSA and EdDSA). RFC 8032 (EdDSA). BIP-340 (Schnorr for Bitcoin). Solana docs on Ed25519 signatures (fetch).

### Part 6: cr-curves, "Why does each chain pick its own curve?"

**Teach.** A signature scheme runs over an elliptic curve, and the curve choice decides speed, how easy safe code is, and which hardware supports it. secp256k1 (Bitcoin, Ethereum) was rare outside crypto. P-256 is the NIST curve built into HSMs, phones and passkeys. Curve25519, the base of Ed25519, was designed to be fast and hard to implement wrongly. A key on one curve can't be used on another. If your hardware doesn't support a chain's curve, you can't keep that chain's keys in it.

**Blockchain case.** A custody team's HSM supports P-256 but not secp256k1 (check the vendor docs at the time of writing), so Ethereum keys can't live in it directly. A phone's secure enclave holds P-256 passkeys, and Ethereum has a proposal to verify P-256 signatures cheaply on chain, so smart wallets can use passkeys (RIP-7212, EIP-7951: fetch status and say "at the time of writing").

**Animate.** Three curve labels, each with a row of logos underneath (as text): chains, HSMs, phones. A secp256k1 key bouncing off an HSM slot labelled P-256. A passkey on a phone signing, and a smart wallet verifying it through a precompile.

**Sim.** Generate a key on each curve with pycryptodome and assert that a signature from one curve fails verification under another. Check P-256 against FIPS 186 test vectors.

**Links.** Part 5. The Blockchain short on keys and addresses. Part 9 (secure hardware).

**Sources.** SEC 2 (secp256k1 parameters). FIPS 186-5 and SP 800-186 (P-256, Ed25519). Bernstein, "Curve25519: new Diffie-Hellman speed records" (2006). RIP-7212 and EIP-7951 (fetch status).

### Part 7: cr-nonce-reuse, "How can one repeated number leak a private key?"

**Teach.** An ECDSA signature uses a secret nonce k. Sign two different messages with the same k, and anyone who sees both signatures can solve two equations for the private key. Even a slightly biased k leaks the key over many signatures. The fix is to derive k from the key and the message (RFC 6979), so it never repeats for different messages and needs no random number generator at signing time. The Blockchain short on zero knowledge showed the same trap in a Schnorr proof; this part is the ECDSA signing case.

**Blockchain case.** Real wallets have shipped this bug. A flawed random number generator in some Android Bitcoin wallets (2013) made nonces repeat, and coins were swept from affected addresses. Fetch the incident write-ups; don't quote amounts from memory. The 2010 PS3 signing key leak is the same math outside crypto. A signing service using RFC 6979 or EdDSA is immune by design.

**Animate.** Two signatures sharing the same r value, highlighted on a block explorer-style list. The two equations side by side, k cancelling out, the private key popping out (toy numbers). The same signer with RFC 6979: two messages, two different nonces.

**Sim.** On a toy curve, sign two messages with the same k and recover the key; assert it matches. With a real curve and library, assert RFC 6979 gives different nonces for different messages, against its test vectors.

**Links.** Parts 5 and 6. The Blockchain shorts on keys and addresses (weak randomness) and on zero knowledge.

**Sources.** RFC 6979. bitcoin.org alert, "Android Security Vulnerability" (August 2013, fetch). fail0verflow, "Console Hacking 2010" talk (27C3), for the PS3 case. Breitner and Heninger, "Biased Nonce Sense" (FC 2019), for biased nonces on chain.

### Part 8: cr-constant-time, "Why must crypto code take the same time every time?"

**Teach.** If code takes longer for some secret values than others, an attacker who can time it learns about the secret. Comparing a MAC byte by byte and stopping at the first mismatch leaks how many bytes matched. Secret-dependent branches and memory lookups leak through timing and CPU caches too. Crypto code is written **constant-time**: same steps, same memory access, whatever the secret. In app code, use the library's constant-time compare, and never write your own crypto.

**Blockchain case.** A signing service checks request MACs (Part 2) with a normal string compare. Mallory measures response times and recovers a valid tag byte by byte. A more advanced case: the Minerva research (2019) found ECDSA implementations whose signing time leaked nonce bits, which leads to key recovery (Part 7). Using the platform's constant-time primitives closes both.

**Animate.** A byte-by-byte compare stopping early, a stopwatch showing longer times for better guesses. Mallory's guess growing one correct byte at a time. A constant-time compare taking the same time for every guess.

**Sim.** A toy early-exit compare with a step counter (no real timing): recover a tag byte by byte using step counts and assert success. The constant-time version gives equal counts. Optionally, Python's `hmac.compare_digest` as the named fix.

**Links.** Parts 2 and 7. The System Design short on signing services.

**Sources.** Kocher, "Timing Attacks on Implementations of Diffie-Hellman, RSA, DSS, and Other Systems" (CRYPTO 1996). Jančár et al., "Minerva: The curse of ECDSA nonces" (TCHES 2020). Python docs, `hmac.compare_digest`.

### Part 9: cr-secure-hardware, "What does secure hardware actually protect?"

**Teach.** An **HSM** keeps keys inside tamper-resistant hardware and signs on request, but the key can't be exported. A phone's **secure enclave** does the same for one device. A **TEE** (such as Intel SGX or AMD SEV) runs ordinary code in memory the host can't read, and can prove what code it is running (**attestation**). All three protect the key from being copied. None stops the key being used for a bad request: whoever can send it requests can sign. Policy and checks still sit outside or around it.

**Blockchain case.** The Blockchain short on key custody showed that the device signs and the key stays in. This part goes further. An HSM-held key still signed what the compromised server asked. A TEE-based signer can enforce withdrawal limits inside the enclave and prove, by attestation, which policy code is running. But TEEs have had published side-channel breaks, so they are a layer, not the whole wall (fetch one TEE vulnerability write-up).

**Animate.** Three boxes: HSM, enclave, TEE. For each, a key trying to leave and bouncing off; then a malicious request walking in the front door and getting signed. A TEE with the policy inside it, rejecting an over-limit request, and an attestation report shown to a client.

**Sim.** A toy signer object that never exposes its key, with and without an internal policy check: assert an over-limit request is signed by the plain one and refused by the policy one. A toy attestation: assert the client accepts only a matching code hash.

**Links.** Parts 4, 6 and 8. The Blockchain short on key custody. The System Design short on signing services.

**Sources.** NIST FIPS 140-3 (cryptographic modules). Apple Platform Security Guide (Secure Enclave). Intel SGX or AMD SEV docs on attestation (fetch). One published TEE side-channel paper (for example Foreshadow, USENIX Security 2018).

### Part 10: cr-mpc-signing, "How do servers sign without anyone holding the key?"

**Teach.** The Blockchain short on key custody walked through threshold signing with shares. This part covers what that walk skipped:
- **Distributed key generation:** the shares are created without anyone ever holding the whole key, which removes the trusted dealer.
- **Proactive refresh:** shares are re-randomised on a schedule, so a share stolen last month becomes useless.
- **Schnorr versus ECDSA:** Schnorr threshold signing is simple because Schnorr is linear (FROST). ECDSA threshold signing needs heavier protocols, and those protocols have had serious published bugs.

**Blockchain case.** MPC wallets at custodians sign Bitcoin and Ethereum transactions with shares spread across servers and devices. In 2023, security researchers disclosed flaws in several threshold ECDSA implementations that could leak key material across signing sessions (fetch the Fireblocks "BitForge" and Verichains "TSSHOCK" write-ups). The lesson for engineers: MPC moves trust from one key into a protocol and its code, which needs the same scrutiny.

**Animate.** Three servers each picking a secret part; their public parts combining into one public key, no full key anywhere. A refresh: all three shares changing while the public key stays fixed; an old stolen share no longer fitting. FROST combining partial signatures into one; ECDSA's longer exchange beside it.

**Sim.** A toy Schnorr threshold scheme on a small group: distributed key generation, a 2-of-3 signature, and a refresh. Assert the combined signature verifies, the public key never changes, and an old share mixed with new ones fails. Check FROST against RFC 9591's test vectors where feasible.

**Links.** Part 5. The Blockchain shorts on key custody and BLS. The System Design shorts on signing services and validator fleets.

**Sources.** RFC 9591 (FROST). Gennaro and Goldfeder, "Fast Multiparty Threshold ECDSA with Fast Trustless Setup" (CCS 2018), or a later threshold ECDSA paper. Fireblocks "BitForge" disclosure and Verichains "TSSHOCK" write-up (2023, fetch). Herzberg et al., "Proactive Secret Sharing" (CRYPTO 1995).

### Part 11: cr-post-quantum, "Will quantum computers break wallets?"

**Teach.** A large enough quantum computer running Shor's algorithm would recover private keys from public keys for elliptic-curve schemes, ECDSA, Schnorr and EdDSA alike. Hashes are only weakened (Grover's algorithm), so hash-based designs hold up. NIST has standardised post-quantum signatures (ML-DSA, SLH-DSA). They are much larger than today's. When such a machine will exist is unknown; say so.

**Blockchain case.** An address that has never signed shows only a hash of its public key, so it is safer than one whose public key is already on chain. Reused addresses and old pay-to-public-key outputs are exposed. Bitcoin and Ethereum both have proposals for post-quantum signatures and migration (for example BIP-360). Fetch their current status and say "proposed" and "at the time of writing". The engineering cost is that signatures many times larger mean bigger transactions and fees.

**Animate.** A public key on chain with a quantum machine reversing the arrow to the private key; a hashed address beside it with no public key to attack. A signature size bar: Ed25519 next to ML-DSA and SLH-DSA. A wallet migrating funds from an exposed address to a new kind.

**Sim.** Tabulate public key and signature sizes from the FIPS documents for ECDSA, Ed25519, ML-DSA and SLH-DSA parameter sets. Assert the post-quantum sizes against the standards. No quantum simulation.

**Links.** Parts 5 and 6. The Blockchain shorts on keys and addresses and on hash functions.

**Sources.** NIST FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA). Shor, "Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer" (1997). BIP-360 (fetch status). An Ethereum post-quantum roadmap post on ethresear.ch or ethereum.org (fetch).
