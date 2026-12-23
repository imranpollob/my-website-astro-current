"""Mallory buys just before Alice and sells just after, as far as Alice's minimum allows."""
from itertools import combinations

from _pools import UNIT, GAS, DIRECT, amount_out, best_route, near

_, quote, share, _chosen = best_route(100 * UNIT)


def run(front, minimum):
    """Mallory front runs the big pool with `front` gold. Returns (alice's total, mallory's gain in gold)."""
    rin, rout = DIRECT["big"]
    bought = amount_out(front, rin, rout) if front else 0
    rin, rout = rin + front, rout - bought
    alice_big = amount_out(share["big"], rin, rout)
    others = sum(amount_out(share[n], *DIRECT[n]) for n in ("middle", "small"))
    total = alice_big + others
    if total < minimum:
        return total, None                       # Alice's whole transaction reverts
    rin, rout = rin + share["big"], rout - alice_big
    back = amount_out(bought, rout, rin) if bought else 0      # silver back into gold
    return total, back - front


for bps in (500, 50):
    minimum = quote * (10_000 - bps) // 10_000
    lo, hi = 0, 1000 * UNIT
    while hi - lo > UNIT // 1000:                # the largest front run Alice still accepts
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if run(mid, minimum)[0] >= minimum else (lo, mid)
    front = lo // UNIT * UNIT                    # whole gold, to keep the numbers short
    got, gain = run(front, minimum)
    assert got >= minimum and gain is not None
    after_gas = gain - 2 * GAS                   # two swaps of her own
    print("tolerance", bps / 100, "minimum", near(minimum), "front", front // UNIT, "alice", near(got),
          "mallory", near(gain), "after gas", near(after_gas))
    assert (after_gas > 0) == (bps == 500)
    # one coin more and Alice's swap reverts, so Mallory gets nothing from her
    pushed, nothing = run(front + 2 * UNIT, minimum)
    assert nothing is None and pushed < minimum
    print("tolerance", bps / 100, "push more front", front // UNIT + 2, "alice", near(pushed), "reverts")
    print("tolerance", bps / 100, "gas in silver", near(2 * GAS), "counted as gold at one for one")


# Could Mallory do better by buying in other pools, or in several at once? Try every choice, with each
# front run sized against Alice's minimum and split by pool depth.
def run_many(pools, front, minimum):
    weight = sum(DIRECT[n][0] for n in pools)
    total, after = 0, {}
    for n, (rin, rout) in DIRECT.items():
        f = front * DIRECT[n][0] // weight if n in pools else 0
        bought = amount_out(f, rin, rout) if f else 0
        rin, rout = rin + f, rout - bought
        got = amount_out(share[n], rin, rout)
        total += got
        after[n] = (rin + share[n], rout - got, f, bought)
    if total < minimum:
        return total, None
    gain = sum(amount_out(b, rout, rin) - f for rin, rout, f, b in after.values() if b)
    return total, gain


for bps in (500, 50):
    minimum = quote * (10_000 - bps) // 10_000
    results = []
    for k in (1, 2, 3):
        for pools in combinations(DIRECT, k):
            lo, hi = 0, 2000 * UNIT
            while hi - lo > UNIT // 1000:
                mid = (lo + hi) // 2
                lo, hi = (mid, hi) if run_many(pools, mid, minimum)[0] >= minimum else (lo, mid)
            gain = run_many(pools, lo, minimum)[1]
            results.append((gain - 2 * k * GAS, gain, pools))
    best_net, best_gain, best_pools = max(results)
    print("tolerance", bps / 100, "best choice of pools", "+".join(best_pools), "after gas", near(best_net))
    print("tolerance", bps / 100, "largest gain before gas over all choices", near(max(r[1] for r in results)))
    assert (best_net > 0) == (bps == 500)
