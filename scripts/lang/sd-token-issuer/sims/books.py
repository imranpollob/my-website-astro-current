"""The design: estimates, the first design that breaks, the fixed design, and a long random run."""
import random

from _model import Issuer, Refused, refused, walk

# ---- estimates, made-up numbers ----
SUPPLY = 10_000_000_000
MINTS_A_DAY = REDEMPTIONS_A_DAY = 500
AVERAGE = 200_000
flow = MINTS_A_DAY * AVERAGE
gap = 86_400 / (MINTS_A_DAY + REDEMPTIONS_A_DAY)
assert flow == REDEMPTIONS_A_DAY * AVERAGE == 100_000_000
assert round(gap) == 86
print(f"supply {SUPPLY}")
print(f"each way a day {flow}")
print(f"seconds between requests {gap:.1f}")


# ---- the first design: mint on every "wire sent" notice ----
def naive(notices):
    """notices: (reference, amount, landed). Mints on each notice, whether the money is there or not."""
    bank, minted, seen = 0, 0, set()
    for ref, amount, landed in notices:
        minted += amount
        if landed and ref not in seen:
            seen.add(ref)
            bank += amount
    return minted, bank


twice = naive([("w1", 100, True), ("w1", 100, True)])
assert twice == (200, 100)
returned = naive([("w2", 100, False)])
assert returned == (100, 0)
print(f"naive notice twice minted {twice[0]} reserve {twice[1]}")
print(f"naive returned wire minted {returned[0]} reserve {returned[1]}")

# ---- the fixed design on the same two wires ----
s = Issuer()
s.approve("alice")
s.add_address("alice", "alice")
s.notice("w2", "alice", 100, False)
refused(s.mint, "w2", "alice", 0)
s.notice("w1", "alice", 100, True)
s.mint("w1", "alice", 0)
s.notice("w1", "alice", 100, True)
refused(s.mint, "w1", "alice", 0)
s.check()
assert s.supply() == s.bank == 100
print(f"fixed notice twice minted {s.supply()} reserve {s.bank}")

# ---- addresses ----
assert refused(s.add_address, "mallory", "mallory") == "not checked"
s.notice("w3", "alice", 100, True)
assert refused(s.mint, "w3", "mallory", 0) == "address not on this customer's list"
s.mint("w3", "alice", 0)
s.check()
print("unlisted address refused")

# ---- a stolen mint key: only what is left of the allowance ----
ALLOWANCE_START = 20_000_000
HONEST_MINTS = [10_000_000, 5_000_000]
ALLOWANCE_LEFT = ALLOWANCE_START - sum(HONEST_MINTS)
assert ALLOWANCE_LEFT == 5_000_000


def thief(allowance, tries, size):
    got = 0
    for _ in range(tries):
        if size > allowance:
            break
        allowance -= size
        got += size
    return got


got = thief(ALLOWANCE_LEFT, 1000, 1_000_000)
assert got == ALLOWANCE_LEFT
assert thief(10**30, 1000, 1_000_000) == 1_000_000_000
print(f"thief with allowance mints {got}")

s = Issuer(allowance=150)
s.approve("alice")
s.add_address("alice", "alice")
s.notice("a", "alice", 100, True)
s.notice("b", "alice", 100, True)
s.mint("a", "alice", 0)
assert s.allowance == 50 and refused(s.mint, "b", "alice", 0) == "over the mint allowance"
s.check()

# ---- freeze ----
s = Issuer()
for c in ("alice", "mallory"):
    s.approve(c)
    s.add_address(c, c)
s.notice("m", "mallory", 100, True)
s.mint("m", "mallory", 0)
s.frozen.add("mallory")
assert refused(s.transfer, 0, "mallory", "alice", 10) == "address frozen"
s.notice("m2", "mallory", 100, True)
assert refused(s.mint, "m2", "mallory", 0) == "address frozen"
s.check()
print("frozen address cannot send or be minted to")

# ---- order matters: the wrong order leaves unbacked tokens ----
bank, supply = 100, 100
bank -= 30                      # wire out first ...
assert supply > bank            # ... and 30 tokens still exist with no money behind them
print(f"wire first then burn: tokens {supply} reserve {bank}")

# ---- the right order, step by step: tokens drop first, the reserve only when the wire leaves ----
s = Issuer()
s.approve("alice")
s.add_address("alice", "alice")
s.notice("w", "alice", 100, True)
s.mint("w", "alice", 0)
ORDER = [(s.supply(), s.bank)]
s.transfer(0, "alice", "redeem", 30)
ORDER.append((s.supply(), s.bank))
s.burn(0, "alice", 30)
ORDER.append((s.supply(), s.bank))
s.wire_out()
ORDER.append((s.supply(), s.bank))
s.check()
assert ORDER == [(100, 100), (100, 100), (70, 100), (70, 70)]
print("redeem (tokens, reserve): " + " ".join(f"{a}/{b}" for a, b in ORDER))

# ---- a bounced payout: still owed ----
s = Issuer()
s.approve("alice")
s.add_address("alice", "alice")
s.notice("w", "alice", 100, True)
s.mint("w", "alice", 0)
s.transfer(0, "alice", "redeem", 40)
s.burn(0, "alice", 40)
assert s.wire_out(bounce=True) == 0
s.check()
assert s.unpaid() == 40 and s.bank == 100 and s.supply() == 60
print(f"bounced payout: still owed {s.unpaid()}")

# ---- the walk ----
for name, a0, a1, supply, bank in walk():
    print(f"walk {name} chain1 {a0} chain2 {a1} tokens {supply} reserve {bank}")
last = walk()[-1]
assert last[1:] == (30_000, 40_000, 70_000, 70_000)

# ---- a long random run across three chains, checked after every step ----
r = random.Random(7)
s = Issuer()
people = ["alice", "bob", "carol"]
for p in people:
    s.approve(p)
    s.add_address(p, p)
counts = {"steps": 0, "refused": 0}
refs = []
for i in range(20_000):
    p, q, c = r.choice(people), r.choice(people), r.randrange(3)
    n = r.randrange(1, 500)
    op = r.choice(["notice", "notice", "mint", "move", "send", "burn", "wire", "cross", "final", "arrive"])
    try:
        if op == "notice":
            if refs and r.random() < 0.4:                  # the bank repeats itself
                ref, who, amt = r.choice(refs)
            else:
                ref, who, amt = f"r{i}", p, n
                refs.append((ref, who, amt))
            s.notice(ref, who, amt, r.random() < 0.7)
        elif op == "mint" and refs:
            ref, who, _ = r.choice(refs)
            s.mint(ref, who, c)
        elif op == "move":
            s.transfer(c, p, q, n)
        elif op == "send":
            s.transfer(c, p, "redeem", n)
        elif op == "burn":
            s.burn(c, p, n)
        elif op == "wire" and s.to_wire:
            s.wire_out(bounce=r.random() < 0.1)
        elif op == "cross":
            s.burn_for(c, p, n, (c + 1) % 3, p)
        elif op == "final" and s.transit:
            s.final(r.choice(sorted(s.transit)))
        elif op == "arrive" and s.next_msg:
            s.mint_from(r.randrange(s.next_msg))            # sometimes early, sometimes a replay
        counts["steps"] += 1
    except (Refused, KeyError):
        counts["refused"] += 1
    s.check()
assert counts["refused"] > 100 and s.supply() > 0 and all(sum(ch.values()) > 0 for ch in s.chains)
print(f"random run steps {counts['steps']} refused {counts['refused']}: tokens never above reserve")
