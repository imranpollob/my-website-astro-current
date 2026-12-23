"""A wallet looks for transfers to Alice in ten toy blocks, using only the header filters."""
import random

from _bloom import TRANSFER, eth_bloom, eth_maybe, padded, who

BLOCKS, LOGS = 10, 150
ALICE = padded(who("Alice"))
TOKEN = who("token")


def build(seed):
    """Alice receives a token in blocks 3 and 8. Every other transfer is between strangers."""
    rng = random.Random(seed)
    chain = []
    for n in range(1, BLOCKS + 1):
        logs = [(TOKEN, [TRANSFER, padded(rng.randbytes(20)), padded(rng.randbytes(20))]) for _ in range(LOGS)]
        if n in (3, 8):
            logs[rng.randrange(LOGS)] = (TOKEN, [TRANSFER, padded(who("Bob")), ALICE])
        chain.append((eth_bloom(logs), logs))
    return chain


def holds(logs):
    return any(t[0] == TRANSFER and t[2] == ALICE for _, t in logs)


def scan(chain):
    maybe = [n for n, (b, _) in enumerate(chain, 1) if eth_maybe(b, TRANSFER) and eth_maybe(b, ALICE)]
    found = [n for n in maybe if holds(chain[n - 1][1])]
    return maybe, found


# the first seed with exactly one false maybe, at block 6
seed = 0
while scan(build(seed))[0] != [3, 6, 8]:
    seed += 1
chain = build(seed)
maybe, found = scan(chain)
assert found == [3, 8] == [n for n, (_, logs) in enumerate(chain, 1) if holds(logs)]  # nothing missed
assert all(eth_maybe(b, TRANSFER) for b, _ in chain)  # every block has some transfer
print("seed", seed, "opened", maybe, "found", found, "opened_for_nothing", sorted(set(maybe) - set(found)))
print("skipped", BLOCKS - len(maybe), "of", BLOCKS)
