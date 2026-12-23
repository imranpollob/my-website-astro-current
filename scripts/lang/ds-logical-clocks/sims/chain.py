"""(height, position, log number) as one clock, and what a reorg does to it. Toy blocks."""
from mempool import BLOCK


def stamps(blocks):
    """blocks: list of (height, [(payment, number of logs)]). Log numbers count through a block."""
    out = []
    for height, txs in blocks:
        log = 0
        for i, (who, logs) in enumerate(txs):
            for _ in range(logs):
                out.append(((height, i, log), who))
                log += 1
    return out


B100 = (100, [("Carol", 1)])
B101 = (101, [(BLOCK[0], 2), (BLOCK[1], 1), (BLOCK[2], 1)])
EVENTS = stamps([B100, B101])
KEYS = [k for k, _ in EVENTS]
assert KEYS == sorted(KEYS) and len(set(KEYS)) == len(KEYS)     # sorting the stamps gives the chain's order
assert KEYS == [(100, 0, 0), (101, 0, 0), (101, 0, 1), (101, 1, 2), (101, 2, 3)]

# A reorg replaces block 101 with another block 101 that orders the payments differently.
OTHER = (101, [(BLOCK[1], 1), (BLOCK[0], 2), (BLOCK[2], 1)])
AFTER = stamps([B100, OTHER])
pos = lambda ev: {who: k[:2] for k, who in ev}
assert pos(EVENTS)[BLOCK[0]] == (101, 0) and pos(AFTER)[BLOCK[0]] == (101, 1)
assert pos(EVENTS)[BLOCK[1]] == (101, 1) and pos(AFTER)[BLOCK[1]] == (101, 0)

if __name__ == "__main__":
    for k, who in EVENTS:
        print(k, who)
    print("after the reorg:")
    for k, who in AFTER:
        print(k, who)
