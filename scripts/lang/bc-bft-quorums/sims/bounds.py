"""The two limits on a quorum size, the usual recipe, and the traps."""
from _quorum import min_overlap, min_honest_overlap


def allowed(n, f):
    """Quorum sizes that are both live (q <= n - f) and safe (2q - n >= f + 1)."""
    return [q for q in range(1, n + 1) if q <= n - f and 2 * q - n >= f + 1]


# A usable quorum exists exactly when n >= 3f + 1.
for f in range(1, 12):
    for n in range(f + 1, 40):
        assert bool(allowed(n, f)) == (n >= 3 * f + 1), (n, f)
print("a safe and live quorum exists only if n >= 3f+1")

for n in (3, 4):
    lo = min(q for q in range(1, n + 1) if 2 * q - n >= 2)
    print(f"line n {n} f 1 safe from {lo} live up to {n - 1} allowed {allowed(n, 1)}")

for f in (1, 2, 3):
    n, q = 3 * f + 1, 2 * f + 1
    assert q == n - f and allowed(n, f) == [q] and min_overlap(n, q) == f + 1
    assert min_honest_overlap(n, q, f) == 1
    assert 3 * q > 2 * n  # the recipe waits for just over two thirds
    print(f"recipe f {f} n {n} q {q} overlap {f + 1}")

# A simple majority of 100 with 33 liars.
n, f = 100, 33
for q in (51, 67):
    share = 2 * q - n
    print(f"hundred q {q} overlap {share} liars {f} honest {max(share - f, 0)}")
assert 2 * 51 - n == 2 <= f and 2 * 67 - n == 34 == f + 1

# Crashes only: a crashed node never votes twice, so sharing one node is enough.
assert min_overlap(3, 2) == 1
for f in range(1, 6):  # 2f + 1 nodes wait for f + 1, and two such groups always share a node
    n, q = 2 * f + 1, f + 1
    assert q == n - f and 2 * q - n == 1
print("crash n 3 f 1 q 2 overlap 1")
