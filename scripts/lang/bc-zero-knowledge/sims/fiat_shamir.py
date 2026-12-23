"""Fiat-Shamir: a hash picks the challenge. What goes into the hash decides whether it can be forged."""
import hashlib
import random

from _zk import CHALLENGES, G, P, Q, challenge, check, example, fake, public, response

# FIPS 180-4 known answer for SHA-256, from NIST's "SHA256.pdf" examples (message "abc")
assert hashlib.sha256(b"abc").hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

ex = example()
a, A, v, V = ex["a"], ex["A"], ex["v"], ex["V"]
WHO = "Peggy"

# the honest one-message proof: (V, r), and anyone recomputes c
c = challenge(G, V, A, WHO)
r = response(a, v, c)
assert check(A, V, challenge(G, V, A, WHO), r)
print(f"honest V {V} c {c} r {r}")

# broken 1: the commitment is left out, so the challenge is known before committing
bad_c = challenge(G, A)
bad_r = next(s for s in range(100, Q) if not check(A, fake(A, bad_c, s), challenge(G, fake(A, bad_c, s), A, WHO), s))
bad_V = fake(A, bad_c, bad_r)
assert check(A, bad_V, challenge(G, A), bad_r)          # the weak check accepts it, for Peggy's key
assert not check(A, bad_V, challenge(G, bad_V, A, WHO), bad_r)  # the full hash rejects it
print(f"no_commitment c {bad_c} r {bad_r} V {bad_V} weak_accepts True full_accepts False")

# broken 2: the public key is left out, so a proof can be built first and a key fitted to it afterwards
rng = random.Random(11)
while True:
    x, s = rng.randrange(1, Q), rng.randrange(1, Q)
    Vk = public(x)
    e = challenge(G, Vk)
    if e == 0:
        continue
    Ak = pow(Vk * pow(public(s), -1, P) % P, pow(e, -1, Q), P)
    if not check(Ak, Vk, challenge(G, Vk, Ak, WHO), s):
        break
assert check(Ak, Vk, challenge(G, Vk), s)
print(f"no_public_key key {Ak} V {Vk} r {s} weak_accepts True full_accepts False")

# even with the full hash, a 16-challenge toy is far too small: a faker just retries offline
rng = random.Random(7)
tries = 0
while True:
    tries += 1
    guess, s = rng.randrange(CHALLENGES), rng.randrange(Q)
    Vg = fake(A, guess, s)
    if challenge(G, Vg, A, WHO) == guess:
        break
assert check(A, Vg, challenge(G, Vg, A, WHO), s) and tries < 200
total = 0
for _ in range(2000):
    n = 0
    while True:
        n += 1
        guess, s = rng.randrange(CHALLENGES), rng.randrange(Q)
        if challenge(G, fake(A, guess, s), A, WHO) == guess:
            break
    total += n
assert 14 < total / 2000 < 18
print(f"offline_grind first_success_after {tries} tries, average {total / 2000:.1f}")
