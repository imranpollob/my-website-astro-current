"""Probabilistic finality: the whitepaper's catch-up odds by blocks on top of the payment's block."""
from _finality import catch_up

# rows of the whitepaper's table (section 11)
assert f"{catch_up(0.1, 0):.7f}" == "1.0000000" and f"{catch_up(0.3, 0):.7f}" == "1.0000000"
for z, p in {1: "0.2045873", 2: "0.0509779", 3: "0.0131722", 4: "0.0034552", 5: "0.0009137", 6: "0.0002428"}.items():
    assert f"{catch_up(0.1, z):.7f}" == p, z
assert f"{catch_up(0.3, 5):.7f}" == "0.1773523" and f"{catch_up(0.3, 10):.7f}" == "0.0416605"

small = [catch_up(0.1, z) for z in range(7)]
assert all(a > b > 0 for a, b in zip(small, small[1:]))       # it falls every block, never to zero
assert all(catch_up(0.1, z) > 0 for z in range(1, 11))      # floats lose it further out
assert 4 < 1 / small[1] < 5.5                                 # "about one in five"
assert 19 < 1 / small[2] < 20.5                               # "about one in twenty"
assert 70 < 1 / small[3] < 80                                 # "about one in seventy five"
assert 4000 < 1 / small[6] < 4200                             # "about one in four thousand"
assert round(100 * catch_up(0.3, 6)) == 13                    # "about thirteen in a hundred"
assert all(catch_up(q, z) == 1.0 for q in (0.5, 0.6) for z in (1, 6, 100))

for q in (0.1, 0.3, 0.5):
    print(f"q {q * 100:.0f} " + " ".join(f"{catch_up(q, z) * 100:.4g}" for z in range(1, 7)))
