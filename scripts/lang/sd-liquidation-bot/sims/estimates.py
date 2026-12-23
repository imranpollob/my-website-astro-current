"""Made-up size: 100,000 loans. Asking about each every block, against a table sorted by trigger price."""
import random
from bisect import bisect_right

from _market import *

LOANS = 100_000
SLOT_S = 12          # ethereum.org, Blocks: a slot every twelve seconds

r = random.Random(7)
loans = []
for _ in range(LOANS):
    eth = r.randint(500, 40_000)                         # half an ether to 40 ether
    h_bp = r.randint(10_300, 25_000)                     # health at the start, in basis points
    debt = value(eth, START_PRICE) * THRESHOLD_BP // h_bp
    loans.append((eth, int(debt)))
assert all(health(e, d, START_PRICE) >= 1 for e, d in loans)

calls = LOANS // SLOT_S
print(f"loans {LOANS} slot {SLOT_S} reads per second {calls}")
assert calls == 8333

# the table: trigger prices, highest first; a loan is unsafe when its trigger is above the price
table = sorted((trigger_price(e, d), i) for i, (e, d) in enumerate(loans))
keys = [t for t, _ in table]
for p in (1_900_00, 1_800_00, 1_600_00):
    hit = {i for _, i in table[bisect_right(keys, p):]}
    brute = {i for i, (e, d) in enumerate(loans) if health(e, d, p) < 1}
    assert hit == brute
    assert all(health(*loans[i], p) < 1 for i in hit)
    print(f"price {p // 100} unsafe {len(hit)} of {LOANS}")
