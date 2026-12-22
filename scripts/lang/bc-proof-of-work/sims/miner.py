"""A toy miner: a real 80-byte header and double SHA-256, with a target easy enough to run here."""
from _pow import dsha, header, mine, number, passes, shown, toy_target, work

PREV = dsha(b"the block before")
ROOT = dsha(b"Alice pays Bob 1")
BITS = 12  # about one hash in 4096 passes
target = toy_target(BITS)


def row(nonce):
    return shown(dsha(header(PREV, ROOT, 1_700_000_000, 0, nonce)))


nonce = mine(PREV, ROOT, target)
assert passes(dsha(header(PREV, ROOT, 1_700_000_000, 0, nonce)), target)
assert all(not passes(dsha(header(PREV, ROOT, 1_700_000_000, 0, n)), target) for n in range(nonce))
assert work(target) == 2**BITS
print(f"target {target:064x}")
print(f"expected {work(target)}")
for n in (0, 1, 2, 3):
    print(f"try {n} {row(n)}")
for n in (nonce - 2, nonce - 1, nonce):
    print(f"last {n} {row(n)}")
print(f"win {nonce}")
# The four first tries are four unrelated numbers, all above the target.
assert len({row(n)[:8] for n in range(4)}) == 4
