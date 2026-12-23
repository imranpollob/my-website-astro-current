"""One supply across three chains: burn and mint, and reconciliation. Toy amounts in millions."""
from _model import Issuer, refused

s = Issuer()
s.approve("alice")
s.add_address("alice", "alice")
for ref, amt, ch in (("a", 600, 0), ("b", 300, 1), ("c", 100, 2)):
    s.notice(ref, "alice", amt, True)
    s.mint(ref, "alice", ch)
s.check()
per = [sum(c.values()) for c in s.chains]
BEFORE = per
assert BEFORE == [600, 300, 100] and s.supply() == s.bank == 1000
print(f"per chain {per[0]} {per[1]} {per[2]} total {s.supply()} reserve {s.bank}")

MOVED = 40
mid = s.burn_for(0, "alice", MOVED, 1, "alice")
s.check()
assert s.supply() == 960 and s.in_transit() == 40
print(f"burned on chain 1: tokens {s.supply()} in transit {s.in_transit()} reserve {s.bank}")
assert refused(s.mint_from, mid) == "burn not final"
s.final(mid)
s.mint_from(mid)
assert refused(s.mint_from, mid) == "message already used"
s.check()
per = [sum(c.values()) for c in s.chains]
AFTER = per
assert AFTER == [560, 340, 100] and s.supply() == 1000
print(f"after mint per chain {per[0]} {per[1]} {per[2]} total {s.supply()}")


# Without waiting for finality: the burn is undone by a reorg after the mint.
def early_mint():
    chain1, chain2 = 100, 0
    chain1 -= 40
    chain2 += 40        # minted at once
    chain1 += 40        # the reorg removes the burn
    return chain1 + chain2


assert early_mint() == 140
print(f"mint before final, then reorg: tokens {early_mint()} reserve 100")


# Reconciliation: the bank and the chains must be read at the same moment.
def read(bank, chains, transit=0):
    return bank - (sum(chains) + transit)      # negative means tokens with no money


BANK_AT_9 = 1000
LATER = [AFTER[0], AFTER[1], AFTER[2] + 1]        # one more dollar wired and minted between the reads
assert read(BANK_AT_9, LATER) == -1               # a false alarm
assert read(BANK_AT_9 + 1, LATER) == 0            # read at the same moment: fine
assert read(1000, [560, 300, 100], transit=40) == 0
assert read(1000, [560, 300, 100]) == 40          # forgetting what is in transit
assert read(1000, [600, 300]) == 100              # forgetting a chain hides 100
print("read at different moments: false gap -1")
print("forgot the third chain: false surplus 100")
