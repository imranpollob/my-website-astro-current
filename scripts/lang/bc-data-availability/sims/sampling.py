"""Random sampling: without erasure coding, with it, and the PeerDAS numbers.

The exact chances are computed without replacement. PeerDAS constants are from the consensus specs
(specs/fulu/das-core.md and presets/mainnet/fulu.yaml).
"""
import random
from fractions import Fraction
from math import comb, log10


def all_found(total, hidden, samples):
    """Chance that every one of `samples` different random pieces is there."""
    return Fraction(comb(total - hidden, samples), comb(total, samples))


def main():
    # 1. no coding: one hidden piece in 64, eight looks
    miss = all_found(64, 1, 8)
    assert miss == Fraction(7, 8)
    print(f"plain pieces 64 hidden 1 samples 8 miss {miss}")
    r = random.Random(11)
    hole = r.randrange(64)
    missing_looks = r.sample([p for p in range(64) if p != hole], 8)  # one of the common, missing runs
    print(f"plain hole {hole} looks {' '.join(map(str, missing_looks))}")

    # 2. coded: 64 pieces, any 32 rebuild, so blocking a rebuild means hiding more than half
    k, total = 32, 64
    assert total - k == k  # hiding exactly half still leaves k pieces: it rebuilds
    hidden = k + 1
    assert total - hidden < k
    for s in range(1, 13):
        assert all_found(total, hidden, s) < Fraction(1, 2 ** s)
    ten = all_found(total, hidden, 10)
    assert ten < Fraction(1, 1000)
    print(f"coded pieces {total} need {k} hidden {hidden} bound_after " + " ".join(f"1/{2 ** s}" for s in (1, 2, 3)))
    print(f"coded ten_samples all_found {float(ten):.6f} below_one_in_thousand yes")
    # the 2018 paper's figures for the with-replacement case
    assert [Fraction(1, 2 ** s) for s in (1, 2, 3)] == [Fraction(1, 2), Fraction(1, 4), Fraction(1, 8)]

    # the walk on the card: one seeded run, the first look that lands on a hole
    rng = random.Random(7)
    pieces = list(range(total))
    holes = sorted(rng.sample(pieces, hidden))
    while True:
        looks = rng.sample(pieces, 10)
        first = next((i for i, p in enumerate(looks) if p in holes), None)
        if first == 2:  # show two good looks and then a hole
            break
    print(f"walk holes {' '.join(map(str, holes))}")
    print(f"walk looks {' '.join(map(str, looks[:first + 1]))}")

    # how often ten looks all succeed, by trial
    trials = 100000
    fooled = sum(all(p not in holes for p in rng.sample(pieces, 10)) for _ in range(trials))
    assert fooled / trials < 0.001
    print(f"trials {trials} fooled {fooled}")

    # 3. PeerDAS
    cells, per_cell, per_blob = 128, 64, 4096
    assert cells * per_cell == 2 * per_blob == 8192  # the blob is doubled
    columns, need, samples = 128, 64, 8
    assert need * 2 == columns
    # Mallory releases 63 columns, one short of a rebuild
    one = all_found(columns, columns - (need - 1), samples)
    assert Fraction(1, 400) < one < Fraction(1, 300)
    print(f"peerdas columns {columns} rebuild_from {need} samples {samples} one_node_fooled 1_in {round(1 / one)}")
    print(f"blob values {per_blob} extended {cells * per_cell}")
    # EIP-7594's union bound: which nodes, which half of the columns, and one half per look
    n = 10000
    table = {200: "-20.04", 300: "-101.55", 400: "-198.24", 500: "-306.34"}
    for hit, stated in table.items():
        eip = log10(comb(n, hit)) + log10(comb(columns, need - 1)) - samples * hit * log10(2)
        assert f"{eip:.2f}" == stated
        print(f"eip7594 nodes {n} fooled {hit} log10_bound {eip:.2f}")
    # the same union bound with the exact without-replacement chance is stricter still
    hit = 200
    exact = log10(comb(n, hit)) + log10(comb(columns, need - 1)) + hit * log10(one)
    assert exact < -20.04
    print(f"crowd nodes {n} fooled {hit} exact_log10_bound {exact:.1f}")


if __name__ == "__main__":
    main()
