"""First design: a GPU takes a whole batch and proves it from start to finish."""
import heapq

from _prover import DEADLINE, INTERVAL, work


def whole_batches(gpus, seconds):
    """Each batch goes, in order, to the GPU that is free first."""
    free = [0] * gpus
    out = []
    for b in range(seconds // INTERVAL):
        sealed = b * INTERVAL
        start = max(sealed, heapq.heappop(free))
        heapq.heappush(free, start + work())
        out.append((sealed, start + work()))
    return out


one = whole_batches(1, 3600)
proven = sum(1 for _, done in one if done <= 3600)
waiting = len(one) - proven
assert len(one) == 60 and proven == 2 and waiting == 58
many = whole_batches(27, 4 * 3600)
delays = [done - sealed for sealed, done in many]
assert max(delays) == min(delays) == 1620 and 1620 > DEADLINE     # keeps up, every proof late

print(f"one gpu minutes per proof {work() // 60}")
print(f"after an hour sealed {len(one)} proven {proven} waiting {waiting}")
print(f"27 gpus every proof takes minutes {delays[0] // 60}")
