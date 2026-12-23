"""Toy full node vs archive node. A toy chain of 12 blocks, one payment each.

The toy full node keeps the state of its last 3 blocks plus a snapshot every 4 blocks.
The toy archive node keeps the state after every block.
"""
from _node import START, apply

TIP, KEEP, SNAP = 12, 3, 4
# Alice and Carol pass one coin back and forth
TXS = []
nonce = {"Alice": 0, "Carol": 0}
for i in range(TIP):
    s, t = ("Alice", "Carol") if i % 3 != 2 else ("Carol", "Alice")
    TXS.append((s, s, t, 1, nonce[s]))
    nonce[s] += 1

states = [START]
for tx in TXS:
    states.append(apply(states[-1], tx))

ARCHIVE = list(range(TIP + 1))
FULL = sorted(set(range(TIP - KEEP + 1, TIP + 1)) | set(range(0, TIP + 1, SNAP)))


def full_query(height, name):
    """Balance at a past block on the full node: nearest kept state below, then replay."""
    base = max(h for h in FULL if h <= height)
    s = states[base]
    for tx in TXS[base:height]:
        s = apply(s, tx)
    return s[name][0], base, height - base


ASK = 7
BAL, BASE, REPLAYED = full_query(ASK, "Alice")

if __name__ == "__main__":
    for h in range(TIP + 1):
        assert full_query(h, "Alice")[0] == states[h]["Alice"][0]
    assert ASK not in FULL and ASK in ARCHIVE and REPLAYED > 0
    print("archive keeps", len(ARCHIVE), "states; full keeps", len(FULL), FULL)
    print(f"Alice at block {ASK}: {BAL} (full node: from snapshot {BASE}, replays {REPLAYED} blocks; archive: 0)")
