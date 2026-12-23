"""A skewed set of addresses: hashing cannot split one busy key. A bucket number in the key can."""
import bisect
import itertools

from _shard import ADDRESSES, BLOCKS, SHARDS, by_mod, h, spread, transfers

SKEW = 1.4            # Zipf-like: address number k is picked in proportion to 1 / (k+1) ** SKEW
BUCKETS = 16
_CUM = list(itertools.accumulate(1 / (k + 1) ** SKEW for k in range(ADDRESSES)))


def zipf(rng):
    return bisect.bisect_left(_CUM, rng.random() * _CUM[-1])


HOT = "addr-0"        # the busiest address: our exchange hot wallet


def run():
    n = len(SHARDS)
    plain = [0] * n
    split = [0] * n
    hot_rows = total = 0
    hot_shards = set()
    for block, i, s, r in transfers(BLOCKS + 1, BLOCKS + 100, zipf, seed=8):
        for who in (s, r):
            total += 1
            plain[by_mod(who, n)] += 1
            if who == HOT:
                hot_rows += 1
                bucket = h(f"{block}:{i}") % BUCKETS
                at = by_mod(f"{who}/{bucket}", n)
                hot_shards.add(at)
            else:
                at = by_mod(who, n)
            split[at] += 1
    return plain, split, hot_rows, total, sorted(hot_shards)


if __name__ == "__main__":
    plain, split, hot_rows, total, hot_shards = run()
    share, after = spread(plain), spread(split)
    hot_share = round(100 * hot_rows / total)
    home = by_mod(HOT, len(SHARDS))
    assert 28 <= hot_share <= 36
    assert share[home] == max(share) and share[home] >= 50        # one shard takes over half
    assert max(after) <= 42 and max(share) - max(after) >= 15     # splitting the key cools that shard
    assert len(hot_shards) == len(SHARDS)                         # but reading it now asks every shard
    print("busiest address: %d percent of all rows" % hot_share)
    print("its shard:", SHARDS[home])
    print("percent per shard:", share)
    print("with %d buckets for that address:" % BUCKETS, after)
    print("shards to ask for that address:", len(hot_shards))
