"""Line fetches for the same sum in two orders, and what happens when it all fits in the cache."""
import sys
sys.dont_write_bytecode = True
from _toy import ACCOUNTS, CACHE_LINES, LINE, PER_LINE, SLOT, Cache, account_order, hash_order, walk

lines_total = ACCOUNTS * SLOT // LINE
a = walk(account_order(), Cache())
h = walk(hash_order(), Cache())
assert PER_LINE == 8 and lines_total == 125_000
assert a.fetched == lines_total                     # every line once, seven hits after each miss
assert h.fetched > 0.99 * ACCOUNTS                  # nearly one fetch for every balance
assert 7.9 < h.fetched / a.fetched <= 8.0           # "eight times the trips"
print(f"accounts={ACCOUNTS} balances_per_line={PER_LINE} lines={lines_total} cache_lines={CACHE_LINES}")
print(f"account_order_fetches={a.fetched} hash_order_fetches={h.fetched} ratio={h.fetched / a.fetched:.2f}")
print(f"used_per_fetch_account={ACCOUNTS / a.fetched:.2f} used_per_fetch_hash={ACCOUNTS / h.fetched:.2f}")

# Sixteen balances in account order: two misses, fourteen hits.
c = Cache()
results = [c.read(i * SLOT) for i in range(16)]
assert results == ([False] + [True] * 7) * 2
print(f"first16_misses={results.count(False)} first16_hits={results.count(True)}")

# The first eight accounts of the hash order: where each one lives.
first = hash_order()[:8]
where = [(i, i // PER_LINE, i % PER_LINE) for i in first]
assert len({line for _, line, _ in where}) == 8     # eight different lines
for i, line, slot in where:
    print(f"hash_step account={i} line={line} slot={slot}")

# A set of balances that fits in the cache: after one pass, neither order misses.
SMALL = 2000
for name, order in (("account", range(SMALL)), ("hash", hash_order(SMALL))):
    c = walk(order, Cache())
    before = c.fetched
    walk(order, c)
    assert before == SMALL * SLOT // LINE == 250 and c.fetched == before
    print(f"small_{name}_first_pass={before} second_pass={c.fetched - before}")
