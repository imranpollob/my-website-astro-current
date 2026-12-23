"""Shamir's 2-of-3 idea on a toy field: any two shares find the secret, one share fits every secret."""
from itertools import combinations

from _share import FAN, NAMES, P, SECRET, SHARES, SLOPE, rebuild, share

print(f"field: whole numbers mod {P}")
print(f"secret {SECRET}, slope {SLOPE}")
for x, y in SHARES.items():
    assert y == SECRET + SLOPE * x < P  # no wrap, so the drawn line is true
    print(f"share {NAMES[x]}: point ({x}, {y})")

for a, b in combinations(SHARES, 2):
    got = rebuild({a: SHARES[a], b: SHARES[b]})
    assert got == SECRET
    print(f"{NAMES[a]} + {NAMES[b]} rebuild {got}")

# One share: for every candidate secret there is exactly one line through the stolen point.
for x, y in SHARES.items():
    fits = {s: [m for m in range(P) if share(x, s, m) == y] for s in range(P)}
    assert all(len(v) == 1 for v in fits.values())
    print(f"{NAMES[x]} alone: {sum(len(v) for v in fits.values())} lines fit, one for each of {P} possible secrets")

# The lines drawn on the card, all through Bob's point.
for s in FAN:
    m = (SHARES[2] - s) * pow(2, -1, P) % P
    assert share(2, s, m) == SHARES[2]
    print(f"a line through Bob's point with secret {s}")
