"""False positive rate against bits per key, in our toy filter and by the formula."""
import random

from _bloom import Bloom, best_k, formula

N, PROBES = 10_000, 100_000
rng = random.Random(7)
last = 1.0
for bpk in (2, 4, 6, 8, 10, 16):
    f = Bloom(bpk * N, best_k(bpk))
    keys = [f"key-{rng.getrandbits(64)}" for _ in range(N)]
    for k in keys:
        f.add(k)
    assert all(f.maybe(k) for k in keys)  # never a false negative
    hits = sum(f.maybe(f"absent-{i}") for i in range(PROBES))
    got, want = hits / PROBES, formula(f.m, f.k, N)
    assert abs(got - want) < max(0.1 * want, 0.0006), (bpk, got, want)
    assert got < last
    last = got
    print(f"bits_per_key {bpk:2} probes {f.k:2} toy {got:.4f} formula {want:.4f}")
    if bpk == 10:
        assert 0.006 < got < 0.011
