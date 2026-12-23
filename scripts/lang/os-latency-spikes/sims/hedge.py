"""Hedged reads: ask a second node after a short wait, take the first answer.

A balance read, which is safe to send twice. A request usually takes about 20 ms. With a chance of
two in a hundred a node stalls for 500 ms more. Independent: each node stalls on its own. Shared: one
cause stalls both nodes at once. The hedge goes out after the 95th percentile of one node's time."""
import random

import _toy as t

N, STALL_P, STALL_MS = 100_000, 0.02, 500


def run(shared):
    r = random.Random(11)
    one, both = [], []
    pairs = []
    for _ in range(N):
        s1 = r.random() < STALL_P
        s2 = r.random() < STALL_P
        if shared:
            s2 = s1
        a = max(10, r.gauss(20, 3)) + STALL_MS * s1
        b = max(10, r.gauss(20, 3)) + STALL_MS * s2
        pairs.append((a, b))
    single = [a for a, _ in pairs]
    delay = t.pct(single, 95)
    hedged = [min(a, delay + b) if a > delay else a for a, b in pairs]
    extra = sum(1 for a, _ in pairs if a > delay) / N
    return t.pct(single, 99), delay, t.pct(hedged, 99), extra


for shared in (False, True):
    p99, delay, hedged, extra = run(shared)
    assert 500 < p99 < 540 and 0.049 < extra < 0.051      # about five in a hundred extra
    if shared:
        assert hedged == p99                               # "did not improve at all"
    else:
        assert hedged < 50                                 # "under a twentieth of a second"
    print(f"{'shared' if shared else 'independent'} p99_ms {p99:.0f} hedge_after_ms {delay:.0f} hedged_p99_ms {hedged:.0f} extra_percent {100 * extra:.1f}")
