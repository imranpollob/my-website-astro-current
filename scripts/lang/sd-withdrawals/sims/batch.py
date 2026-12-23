"""Bitcoin transaction sizes from Bitcoin Optech's payment batching page (one input, change output)."""
from _facts import INPUT_VBYTES, OUTPUT_VBYTES, OVERHEAD_VBYTES


def size(receivers):
    return OVERHEAD_VBYTES + INPUT_VBYTES + OUTPUT_VBYTES * (receivers + 1)


one, five = size(1), size(5)
assert one == 140 and five == 264              # the page's own two numbers
assert round(five / 5) == 53
saved = 1 - five / (5 * one)
assert saved > 0.6
print(f"one payment {one}")
print(f"five alone {5 * one}")
print(f"five batched {five}")
print(f"each in batch {five / 5:.0f}")
print(f"saved percent {saved * 100:.0f}")
