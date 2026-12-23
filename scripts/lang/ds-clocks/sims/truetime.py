"""A toy of Spanner's commit wait.

Each clock is wrong by at most EPS. TT.now() is the range [local - EPS, local + EPS].
A write takes the top of the range as its stamp. With commit wait, it is shown only once the
bottom of the range has passed the stamp. A second write starts after the first one is shown.
"""
import random

EPS_MS = 4.0          # the paper's usual value of epsilon
TRIALS = 100_000


def inversions(wait, seed=7):
    rng = random.Random(seed)
    bad, waits = 0, []
    for _ in range(TRIALS):
        t = rng.uniform(0, 1000)
        err_a, err_b = rng.uniform(-EPS_MS, EPS_MS), rng.uniform(-EPS_MS, EPS_MS)
        s1 = t + err_a + EPS_MS
        shown = t
        if wait:
            shown = s1 - err_a + EPS_MS + 1e-9        # first moment with local - EPS > s1
            assert shown + err_a - EPS_MS > s1
            waits.append(shown - t)
        start = shown + rng.uniform(0, 2)             # the next write starts 0 to 2 ms later
        s2 = start + err_b + EPS_MS
        bad += s2 <= s1
    return bad, waits


BAD_NOWAIT, _ = inversions(False)
BAD_WAIT, WAITS = inversions(True)
WAIT_MS = round(sum(WAITS) / len(WAITS))
assert BAD_WAIT == 0 and BAD_NOWAIT > 0
assert WAIT_MS == 2 * EPS_MS

if __name__ == "__main__":
    print(f"epsilon {EPS_MS:g} ms, commit wait {WAIT_MS} ms")
    print(f"without wait: {BAD_NOWAIT} of {TRIALS} later writes stamped earlier; with wait: {BAD_WAIT}")
