"""Mint too early, and a reorg on the home chain leaves wrapped coins with nothing locked behind them.

Mallory locks 5. The longer branch that replaces it holds a conflicting spend of the same 5 coins,
so the lock cannot be included again.
"""


def run(wait_final):
    old = ["b1", "b2 lock"]                      # the far chain has seen one new block: the lock
    new = ["b1", "b2x spend_elsewhere", "b3x"]   # a longer branch (toy longest-chain rule)
    wrapped = 0
    if not wait_final:
        wrapped = 5                              # minted as soon as the lock was seen
    chain = max(old, new, key=len)
    assert chain == new
    locked = 5 if any(x.endswith("lock") for x in chain) else 0
    if wait_final:
        wrapped = 5 if locked else 0             # mint only once the home chain can no longer drop it
    kept = 5 - locked                            # the coins Mallory still controls on the home side
    return locked, kept, wrapped


for name, wait in (("early", False), ("after_final", True)):
    locked, kept, wrapped = run(wait)
    print(f"{name} locked {locked} mallory_keeps {kept} wrapped {wrapped}")
assert run(False) == (0, 5, 5)
assert run(True) == (0, 5, 0)
