"""Toy block packing for a launch day. NOT Agave's scheduler: it sorts once by the documented priority
formula and adds what still fits under the block cap and the per-writable-account cap, counting the
requested cost. getRecentPrioritizationFees is modelled as Agave's prioritization fee cache does it:
per block, the lowest unit price that landed, raised to each queried account's lowest landed price.
"""
import random

from _common import (ACCOUNT_CU, ALICE, BLOCK_CU, HOT, budget_of, cost, priority_fee, rank, withdrawal,
                     writable)

PRICE = 100_000
SIZED = 797


def tx(name, price, tx_cost, accounts, limit):
    return dict(name=name, price=price, cost=tx_cost, accounts=accounts,
                rank=rank(priority_fee(price, limit), tx_cost))


def ours(price, limit, name="ours"):
    msg = withdrawal(price=price, limit=limit)
    units = budget_of(msg)[1]
    return tx(name, price or 0, cost(msg), writable(msg), units)


def traffic(rng):
    launch = [tx(f"launch-{i}", rng.randrange(1_000_000, 5_000_001), 200_000, ["pool", f"trader-{i}"], 180_000)
              for i in range(400)]
    other = [tx(f"other-{i}", rng.randrange(1_000, 50_001), 150_000, [f"acct-{i}"], 130_000)
             for i in range(300)]
    # Earlier withdrawals from the same hot wallet.
    mine = [tx(f"mine-{i}", rng.randrange(20_000, 200_001), 18_509, [HOT.pubkey(), f"user-{i}"], SIZED)
            for i in range(10)]
    return launch + other + mine


def pack(txs, account_cap=ACCOUNT_CU):
    used, per, landed = 0, {}, []
    for t in sorted(txs, key=lambda t: -t["rank"]):
        if used + t["cost"] > BLOCK_CU or any(per.get(a, 0) + t["cost"] > account_cap for a in t["accounts"]):
            continue
        used += t["cost"]
        for a in t["accounts"]:
            per[a] = per.get(a, 0) + t["cost"]
        landed.append(t)
    return landed, used, per


def recent_fee(landed, keys):
    fee = min(t["price"] for t in landed)
    for k in keys:
        prices = [t["price"] for t in landed if k in t["accounts"]]
        if prices:
            fee = max(fee, min(prices))
    return fee


base = traffic(random.Random(7))
zero = ours(None, None)               # the stuck one: no price and no limit instruction
zero_units = budget_of(withdrawal())[1]
assert zero_units == 3_000 + 200_000
good = ours(PRICE, SIZED)
assert zero["cost"] == 220_708 and good["cost"] == 18_509

landed, used, per = pack(base + [zero])
names = {t["name"] for t in landed}
launch_in = [t for t in landed if t["name"].startswith("launch")]
other_in = [t for t in landed if t["name"].startswith("other")]
assert per["pool"] == ACCOUNT_CU and len(launch_in) == 100        # the pool's share is full
assert 0 < len(other_in) < 300 and used <= BLOCK_CU
assert "ours" not in names                                        # no tip, default room: left out
assert all(t["rank"] > zero["rank"] for t in base)                # it ranked last
print("launch wanted", 400 * 200_000, "got", per["pool"], "of block", BLOCK_CU)
print("launch landed", len(launch_in), "of 400; others landed", len(other_in), "of 300")
print("no tip, default limit", zero_units, ": cost", zero["cost"], "rank", zero["rank"], "landed no")

landed2, _, per2 = pack(base + [good])
assert "ours" in {t["name"] for t in landed2} and per2["pool"] == ACCOUNT_CU
lowest_launch = min(t["price"] for t in landed2 if t["name"].startswith("launch"))
assert good["rank"] > max(t["rank"] for t in base if t["name"].startswith("other"))
assert good["rank"] < min(t["rank"] for t in base if t["name"].startswith("launch"))
assert lowest_launch > 30 * PRICE
print("sized limit, price", PRICE, ": cost", good["cost"], "rank", good["rank"], "landed yes")
print("lowest launch price that landed", lowest_launch)

# Without the per-account cap, the launch would take the whole block and push ours out.
nocap, _, per3 = pack(base + [good], account_cap=BLOCK_CU)
assert per3["pool"] == BLOCK_CU and "ours" not in {t["name"] for t in nocap}
print("no account cap: launch takes", per3["pool"], "ours landed no")

# The same fee offered, less room asked: ranked far higher.
fee = priority_fee(PRICE, 206_000)
loose_rank, tight_rank = rank(fee, cost(withdrawal(price=PRICE))), rank(fee, good["cost"])
assert tight_rank > 10 * loose_rank
print("same tip", fee, ": default room rank", loose_rank, "sized room rank", tight_rank)

# At this price, the sized one pays far less than the default one and still ranks higher.
assert good["rank"] > rank(priority_fee(PRICE, 206_000), cost(withdrawal(price=PRICE)))
print("same price, default rank", loose_rank, "sized rank", good["rank"])
# For a transfer this small, the size does much of the work: even with no tip it would land in this toy.
bare = ours(0, SIZED)
assert "ours" in {t["name"] for t in pack(base + [bare])[0]} and bare["rank"] < good["rank"]
print("sized limit, no tip: rank", bare["rank"], "landed yes")

# What the recent-fees call reports for a block that does not hold our new withdrawal yet.
past, _, _ = pack(base)
floor_all = recent_fee(past, [])
floor_mine = recent_fee(past, [HOT.pubkey(), ALICE])
floor_pool = recent_fee(past, ["pool"])
mine_prices = sorted(t["price"] for t in past if HOT.pubkey() in t["accounts"])
assert floor_all < floor_mine == mine_prices[0] < floor_pool
assert floor_pool > 30 * floor_mine
print("recent fee, no accounts", floor_all)
print("recent fee, hot wallet and Alice", floor_mine)
print("recent fee, launch pool", floor_pool)
print("hot wallet prices that landed", *mine_prices)
