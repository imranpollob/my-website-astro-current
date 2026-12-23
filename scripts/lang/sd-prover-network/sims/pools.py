"""How big should the pool be? Slow jobs and retries included."""
from _prover import DEADLINE, SLOW_CHANCE, delays, late, median, run, unproven

N = 1000
res = {}
for pool in (28, 32, 64):
    r = run(N, pool=pool, slow=SLOW_CHANCE, retry=60)
    res[pool] = (median(delays(r)), late(r), r["busy"] / N / 60)
    print(f"pool {pool} typical {res[pool][0]} late {res[pool][1]} gpus of work {res[pool][2]:.1f}")
assert 28 < res[28][2] < 28.2                                     # "about twenty eight"
assert res[32][0] == 180 and res[32][1] == 0 and res[64][0] == 160
longer = run(3 * N, pool=28, slow=SLOW_CHANCE, retry=60)
assert late(longer) > 5 * res[28][1]                              # it never catches up
print(f"pool 28 over {3 * N} batches late {late(longer)}")

# Capacity above arrivals: the backlog stays small. Below: it keeps growing.
for pool in (24, 32):
    r = run(240, pool=pool, slow=SLOW_CHANCE, retry=60)
    seen = [unproven(r, h * 3600) for h in (1, 2, 3, 4)]
    print(f"pool {pool} batches unproven each hour {' '.join(map(str, seen))}")
    if pool == 24:
        assert seen == sorted(seen) and seen[-1] > 30
    else:
        assert max(seen) <= 5
