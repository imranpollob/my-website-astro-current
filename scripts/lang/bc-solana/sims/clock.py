"""A toy Proof of History clock: each SHA-256 output is the next input; events are mixed in
(Solana whitepaper, section 4)."""
import hashlib

# FIPS 180-2 known-answer vector for SHA-256("abc")
assert hashlib.sha256(b"abc").hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

STEPS = 8
SEED = hashlib.sha256(b"start").digest()


def chain(events, start=SEED, first=1, steps=STEPS):
    h, out = start, []
    for n in range(first, first + steps):
        h = hashlib.sha256(h + (hashlib.sha256(events[n].encode()).digest() if n in events else b"")).digest()
        out.append(h)
    return out


EVENTS = {3: "Alice pays Bob", 6: "Carol pays shop"}
good = chain(EVENTS)

# Others check pieces side by side: each segment only needs the hash before it.
ok = []
for k in range(4):
    start = SEED if k == 0 else good[2 * k - 1]
    ok.append(chain(EVENTS, start=start, first=2 * k + 1, steps=2) == good[2 * k:2 * k + 2])
assert all(ok)

# Moving an event changes every hash from that step on.
moved = chain({2: "Alice pays Bob", 6: "Carol pays shop"})
assert moved[0] == good[0] and all(a != b for a, b in zip(moved[1:], good[1:]))

for n, h in enumerate(good, 1):
    print(f"step {n} {h.hex()[:4]} {EVENTS.get(n, '-')}")
print(f"moved_first_different_step 2 segments_checked {sum(ok)}")
