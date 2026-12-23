"""Economic finality's clock: how long a block waits to be finalized when everyone votes."""
from _finality import Chain, EPOCH_SECONDS, SLOTS, SLOT_SECONDS

assert SLOT_SECONDS == 12 and SLOTS == 32 and EPOCH_SECONDS == 384  # "about six minutes"

chain = Chain()
everyone = range(100)
done = {}  # checkpoint epoch -> the epoch at whose end it was first finalized
for _ in range(20):
    ending = chain.epoch
    chain.end_epoch(everyone)
    done.setdefault(chain.finalized, ending)
for n in range(3, 18):
    assert done[n] == n + 1, (n, done[n])  # checkpoint n is final at the end of epoch n + 1


def wait_slots(offset, epoch=10):
    """A block at `offset` in `epoch` is covered by the first checkpoint at or after it."""
    block = epoch * SLOTS + offset
    checkpoint = epoch if offset == 0 else epoch + 1
    return (done[checkpoint] + 1) * SLOTS - block


waits = [wait_slots(k) for k in range(SLOTS)]
assert waits[0] == 64                                   # a checkpoint itself: two epochs
assert min(waits[1:]) == 65 and max(waits[1:]) == 95    # any other block
low, high = 65 * SLOT_SECONDS / 60, 95 * SLOT_SECONDS / 60
mean = sum(waits) / len(waits) * SLOT_SECONDS / 60
assert low == 13 and high == 19 and 15 < mean < 16.5    # "about thirteen to nineteen minutes"
print(f"epoch {EPOCH_SECONDS / 60} min, checkpoint waits {waits[0]} slots = {waits[0] * SLOT_SECONDS / 60} min")
print(f"other blocks {low:.0f} to {high:.0f} min, mean {mean:.1f} min")
