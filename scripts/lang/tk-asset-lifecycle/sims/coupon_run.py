"""A toy run of one coupon for 10,000 holders: the list, the claims and the reconciliation.

The bank's books say who was on the list at the record date. The chain says who was paid.
One wallet is frozen, so its claim fails; reconciliation finds exactly that row.
"""
import random

rng = random.Random(7)
HOLDERS, COUPON = 10_000, 25

books = {f"holder{i:05d}": rng.randint(1, 50) for i in range(HOLDERS - 2)}
books["alice"], books["carol"] = 30, 10
live = dict(books)  # balances keep moving after the record date

# Trades after the record date do not change the list.
names = sorted(books)
buyers = [f"buyer{i:03d}" for i in range(200)]
for seller, buyer in zip(rng.sample([n for n in names if n not in ("alice", "carol")], 199) + ["alice"], buyers):
    live[buyer] = live.pop(seller)

owed = {h: n * COUPON for h, n in books.items()}
assert len(owed) == HOLDERS
assert "alice" not in live and owed["alice"] == 750

frozen = {"carol"}
paid = {}


def claim(holder):
    """One claim. It fails alone, and can be tried again."""
    if holder in paid or holder not in owed or holder in frozen:
        return False
    paid[holder] = owed[holder]
    return True


for h in sorted(owed):
    claim(h)


def breaks():
    return sorted(h for h in owed if paid.get(h, 0) != owed[h])


first = breaks()
assert first == ["carol"]
assert not claim("buyer000") and not claim("alice")  # a later buyer, and a second claim
left = sum(owed.values()) - sum(paid.values())
assert left == owed["carol"] == 250

print("holders on the list", len(owed))
print("claims paid at first", len(paid))
print("breaks at first", len(first), first[0])
print("money still owed", left)

frozen.clear()
assert claim("carol")
assert breaks() == []
assert sum(paid.values()) == sum(owed.values())
print("claims paid after the fix", len(paid))
print("breaks after the fix", len(breaks()))
