"""A fake account below zero shrinks the total. Who can catch it?"""
from _toy import (CUSTOMERS, FAKE_BALANCE, FAKE_SLOT, SHORT_HELD, build,
                  cheating_leaves, leaf, prove, verify)

levels = build(cheating_leaves())
root = levels[-1][0]
true_owed = sum(b for _, b in CUSTOMERS)
assert FAKE_BALANCE == -50 and FAKE_SLOT == 6
assert true_owed == 200 and root[0] == 150
assert SHORT_HELD < true_owed and SHORT_HELD >= root[0]     # short, yet looks fine

catch, fooled = [], []
for i, (name, bal) in enumerate(CUSTOMERS):
    if name == "empty":
        continue
    ok, why, _ = verify(leaf(name, bal), i, prove(levels, i), root)
    if ok:
        fooled.append(name)
    else:
        assert why == "negative"
        catch.append(name)

assert catch == ["Erin", "Frank", "Heidi"]
assert fooled == ["Alice", "Bob", "Carol", "Dan"]
assert all(p[0] >= 0 for p in prove(levels, 0))             # all of Alice's boxes are positive
assert levels[1][3][0] == -35

for d, row in enumerate(levels):
    print("level", d, " ".join(str(s) for s, _ in row))
print(f"root says {root[0]} true {true_owed} held {SHORT_HELD}")
print("catch", " ".join(catch))
print("pass", " ".join(fooled))
print("alice siblings", " ".join(str(p[0]) for p in prove(levels, 0)))
