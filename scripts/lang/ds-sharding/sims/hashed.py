"""Shards by hash of the address, one row filed under the sender and one under the receiver."""
from _shard import BLOCKS, SHARDS, by_mod, even, spread, transfers

ALICE = "addr-42"
BOB = "addr-1"
WINDOW = (BLOCKS + 1, BLOCKS + 100)


def run():
    n = len(SHARDS)
    rows = [0] * n
    block_shards = {}
    alice_shards = set()
    split = total = 0
    for block, _, s, r in transfers(*WINDOW, even, seed=8):
        a, b = by_mod(s, n), by_mod(r, n)
        rows[a] += 1
        rows[b] += 1
        block_shards.setdefault(block, set()).update((a, b))
        total += 1
        split += a != b
        for who, at in ((s, a), (r, b)):
            if who == ALICE:
                alice_shards.add(at)
    alice_home = by_mod(ALICE, n)
    return rows, block_shards, alice_shards, alice_home, split, total


if __name__ == "__main__":
    rows, block_shards, alice_shards, alice_home, split, total = run()
    share = spread(rows)
    assert by_mod(BOB, len(SHARDS)) == 0 != alice_home            # Bob is on another shard
    assert all(31 <= p <= 36 for p in share)                     # new writes spread evenly
    assert alice_shards == {alice_home}                          # Alice's rows: one shard
    assert all(len(v) == 3 for v in block_shards.values())       # one block's rows: every shard
    pct = round(100 * split / total)
    assert 64 <= pct <= 69                                       # two rows of a transfer: often two shards
    print("new rows, percent per shard", share)
    print("Alice's shard:", SHARDS[alice_home])
    print("Bob's shard:", SHARDS[by_mod(BOB, len(SHARDS))])
    print("shards touched by each block:", sorted({len(v) for v in block_shards.values()}))
    print("transfers whose two rows sit on different shards: %d percent" % pct)
