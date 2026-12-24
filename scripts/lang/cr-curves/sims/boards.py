"""Toy: the same secret number on two boards lands on different dots."""
from _toy import E_D, K_A, K_B, K_G, P, R_A, R_B, R_G, add, hops, order, points

SECRET = 13
boards = {"K": (K_A, K_B, K_G), "R": (R_A, R_B, R_G)}
land = {}
for name, (a, b, g) in boards.items():
    pts = points(a, b)
    n = order(g, a)
    assert g in pts and n == len(pts) + 1, "G must reach every dot"
    path = hops(SECRET, g, a)
    assert all(h in pts for h in path)
    land[name] = path[-1]
    print(f"board {name}: y^2 = x^3 + {a}x + {b} mod {P}, {len(pts)} dots, G {g}, {SECRET} hops land on {path[-1]}")
assert land["K"] != land["R"]
assert land["K"] == (13, 21)  # as in the Blockchain short on keys
