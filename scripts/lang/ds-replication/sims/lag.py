"""Toy model: read a follower a tenth of a second after writing. How often is the answer old?

The delay until the follower applies a write is random (exponential) around the average lag.
The second part compares what a synchronous commit waits for: the follower saving the entry to
disk, or the follower applying it so that queries can see it.
"""
import random

READ_AFTER = 0.100
N = 100_000


def stale_share(lag, rng):
    return sum(rng.expovariate(1 / lag) > READ_AFTER for _ in range(N)) / N


def sync_stale_share(wait_for, rng):
    """Read the follower the moment the client hears "done"."""
    stale = 0
    for _ in range(10_000):
        saved = rng.uniform(0.005, 0.015)            # entry received and written to disk
        applied = saved + rng.uniform(0.001, 0.050)  # replayed, so queries can see it
        done = saved if wait_for == "saved" else applied
        stale += done < applied
    return stale / 10_000


rng = random.Random(7)
print(f"read {READ_AFTER * 1000:.0f} ms after the write")
shares = {ms: stale_share(ms / 1000, rng) for ms in (10, 100, 1000)}
assert shares[10] < 0.001 and 0.36 < shares[100] < 0.38 and 0.89 < shares[1000] < 0.92
for ms, s in shares.items():
    print(f"lag {ms} ms: {s * 100:.1f} stale reads in 100")

saved, applied = sync_stale_share("saved", rng), sync_stale_share("applied", rng)
assert saved > 0 and applied == 0
print(f"sync, wait until saved: stale reads possible: {'yes' if saved else 'no'}")
print(f"sync, wait until applied: stale reads possible: {'yes' if applied else 'no'}")
