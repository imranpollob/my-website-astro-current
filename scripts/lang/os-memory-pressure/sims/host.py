"""A 16 GB machine as N1 grows: cache gives way, then swap, then the out of memory killer."""
from _mem import CACHE_FLOOR_GB, SWAP_GB, block_ms, host_state

states = []
for want in [4.0, 4.8, 8.0, 12.0, 15.5, 17.5, 19.5, 20.0]:
    in_ram, cache, free, swapped, killed = host_state(want)
    states.append((want, in_ram, cache, free, swapped, killed))
    print(f"state want {want} ram {in_ram} cache {cache} free {free} swap {swapped} killed {int(killed)}")

# Order: free memory goes first, then clean cache, then swap, then the kill.
for want, in_ram, cache, free, swapped, killed in states:
    if cache < 11.2:
        assert free == 0
    if swapped > 0:
        assert cache == CACHE_FLOOR_GB
    if killed:
        assert swapped == SWAP_GB
    else:
        assert round(swapped + in_ram, 2) == want
assert [s[-1] for s in states] == [False] * 7 + [True]
assert host_state(8.0)[1] < 11.2 and host_state(8.0)[3] == 0

fast, slow = block_ms(12.0), block_ms(19.5)
print(f"block_ms no_swap {fast:.0f}")
print(f"block_ms swap_full {slow:.0f}")
assert round(fast) == 100 and 480 <= slow <= 540          # "a tenth of a second", "half a second"
