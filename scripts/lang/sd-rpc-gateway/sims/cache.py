"""Toy gateway cache. The call mix and the chain are made up.

A key is (address, block). The gateway always turns a tag into a real block before
it looks in the cache. "latest" moves every block, "finalized" once an epoch.
"""
import random

from _facts import EPOCH_SLOTS, SLOT_SECONDS

rng = random.Random(7)

# 1. hit rate by tag
ADDRESSES = 1_000
WEIGHTS = [1 / rank for rank in range(1, ADDRESSES + 1)]   # a few addresses are popular
CALLS_PER_SECOND = 100
LATEST_SHARE = 0.7
BLOCKS = EPOCH_SLOTS * 10
calls = {"latest": 0, "finalized": 0}
hits = {"latest": 0, "finalized": 0}
seen = set()
for block in range(10_000, 10_000 + BLOCKS):
    final = (block // EPOCH_SLOTS - 2) * EPOCH_SLOTS       # about two epochs behind
    for address in rng.choices(range(ADDRESSES), WEIGHTS, k=CALLS_PER_SECOND * SLOT_SECONDS):
        tag = "latest" if rng.random() < LATEST_SHARE else "finalized"
        key = (address, block if tag == "latest" else final)
        calls[tag] += 1
        hits[tag] += key in seen
        seen.add(key)
rate = {tag: 100 * hits[tag] / calls[tag] for tag in calls}
assert rate["finalized"] > rate["latest"] + 20             # "far more often"
print(f"hit rate latest {rate['latest']:.0f}")
print(f"hit rate finalized {rate['finalized']:.0f}")


# 2. the card example: block 100 is replaced, two ways of filing the answer
def ask(cache, key, chain, number):
    """Return Alice's balance at block `number`, filing the answer under `key`."""
    if key not in cache:
        cache[key] = chain[number][1]
    return cache[key]


chain = {100: ("100a", 15)}
by_number, by_hash = {}, {}
assert ask(by_number, 100, chain, 100) == 15
assert ask(by_hash, chain[100][0], chain, 100) == 15
chain[100] = ("100b", 10)                                   # the reorg
stale = ask(by_number, 100, chain, 100)
fresh = ask(by_hash, chain[100][0], chain, 100)
assert stale == 15 and fresh == 10
print(f"block 100 before reorg hash 100a balance 15")
print(f"block 100 after reorg hash 100b balance {chain[100][1]}")
print(f"filed by number says {stale}")
print(f"filed by hash says {fresh}")

# 3. many reorgs. Three ways to file: by number, by hash, and by number only when the
# block was already finalized at the moment the answer was saved.
chain, by_number, by_hash, settled = {}, {}, {}, {}
wrong_number = wrong_hash = wrong_settled = stale_after_final = 0
tip, serial = 0, 0


def new_block(number):
    global serial
    serial += 1
    chain[number] = (f"h{serial}", rng.randrange(1_000_000))


for number in range(100):
    new_block(number)
tip = 99
for _ in range(20_000):
    roll = rng.random()
    if roll < 0.05:
        tip += 1
        new_block(tip)
    elif roll < 0.07:                                       # a short reorg near the head
        for number in range(tip - rng.randrange(3), tip + 1):
            new_block(number)
    final = tip - 70                                        # reorgs here never reach this far
    number = tip - rng.choice([0, 0, 1, 2, 5, 90])
    truth = chain[number][1]
    got = ask(by_number, number, chain, number)
    wrong_number += got != truth
    stale_after_final += number <= final and got != truth
    wrong_hash += ask(by_hash, chain[number][0], chain, number) != truth
    if number <= final:
        wrong_settled += ask(settled, number, chain, number) != truth
assert wrong_number > 0 and wrong_hash == 0 and wrong_settled == 0
assert stale_after_final > 0        # an early answer filed by number stays wrong after finality
print("random reorgs: number keys wrong " + ("sometimes" if wrong_number else "never"))
print("random reorgs: number keys filed early, still wrong after finality " + ("sometimes" if stale_after_final else "never"))
print(f"random reorgs: hash keys wrong {wrong_hash}")
print(f"random reorgs: number keys saved only when finalized, wrong {wrong_settled}")
