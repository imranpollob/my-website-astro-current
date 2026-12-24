"""Checking a block's signatures together (ethresear.ch, "Fast verification of multiple BLS
signatures"): final exponentiations drop from n to 1, Miller loops from 2n to n + 1 when each
signature is on one message. The random weights stop two bad signatures cancelling. The second
part is a toy that does the check in the exponent, not real BLS."""
import random

import _toy

N = 128
separate_loops, separate_finals = 2 * N, N
batch_loops, batch_finals = N + 1, 1
print(f"signatures {N}")
print(f"one_by_one miller_loops {separate_loops} final_exps {separate_finals}")
print(f"together miller_loops {batch_loops} final_exps {batch_finals}")
# Toy weight: each of the two heavy steps costs one unit (extra multiplications ignored).
ratio = (batch_loops + batch_finals) / (separate_loops + separate_finals)
print(f"heavy_steps_ratio {ratio:.2f}")
assert 0.3 < ratio < 0.4
# The toy time for checking signatures, before and after, counting only the heavy steps.
sig_ms = dict((_toy.name(s), ms) for s, ms in _toy.CPU)["importBlock;checkSigs"]
print(f"check_sigs_ms one_by_one {sig_ms:.0f} together {sig_ms * ratio:.0f}")
assert sig_ms == 45 and round(sig_ms * ratio) == 15

# Toy: a "signature" is sk * h mod q, and "verify" checks s == sk * h.
q = 2**61 - 1
rng = random.Random(7)
sks = [rng.randrange(1, q) for _ in range(N)]
hs = [rng.randrange(1, q) for _ in range(N)]
good = [sk * h % q for sk, h in zip(sks, hs)]
d = 12345
bad = list(good)
bad[0] = (bad[0] + d) % q
bad[1] = (bad[1] - d) % q
assert bad[0] != good[0] and bad[1] != good[1]


def together(sigs, weights):
    lhs = sum(w * s for w, s in zip(weights, sigs)) % q
    rhs = sum(w * sk * h for w, sk, h in zip(weights, sks, hs)) % q
    return lhs == rhs


ones = [1] * N
weights = [rng.randrange(1, q) for _ in range(N)]
print(f"good_batch_passes {together(good, weights)}")
print(f"two_bad_unweighted_passes {together(bad, ones)}")
print(f"two_bad_weighted_passes {together(bad, weights)}")
assert together(good, weights) and together(bad, ones) and not together(bad, weights)
one_by_one = [s == sk * h % q for s, sk, h in zip(bad, sks, hs)]
assert one_by_one.count(False) == 2
