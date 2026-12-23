"""Shards by block range: new writes all hit the newest shard; block queries stay local, address queries do not."""
from _shard import BLOCKS, PER_BLOCK, SHARDS, by_range, even, transfers

NEW_FIRST, NEW_LAST = BLOCKS + 1, BLOCKS + 100       # the next hundred blocks to arrive
QUERY = (1200, 1300)                                 # "all transfers in blocks 1,200 to 1,300"
ALICE = "addr-42"


def run():
    new = [0] * len(SHARDS)
    for block, _, _, _ in transfers(NEW_FIRST, NEW_LAST, even, seed=8):
        new[by_range(block)] += 1
    query = sorted({by_range(b) for b in range(QUERY[0], QUERY[1] + 1)})
    alice = sorted({by_range(b) for b, _, s, r in transfers(1, BLOCKS, even) if ALICE in (s, r)})
    return new, query, alice


if __name__ == "__main__":
    new, query, alice = run()
    assert new == [0, 0, 100 * PER_BLOCK]            # every new row lands on S3
    assert query == [1]                              # one shard answers the block query
    assert alice == [0, 1, 2]                        # Alice's history is on all three
    print("new rows per shard", new)
    print("shards asked for blocks %d to %d:" % QUERY, [SHARDS[i] for i in query])
    print("shards holding Alice's history:", [SHARDS[i] for i in alice])
