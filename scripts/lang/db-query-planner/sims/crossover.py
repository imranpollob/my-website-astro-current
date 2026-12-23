"""Which plan is cheapest as the number of matching rows grows."""
import _toy as t

winners, last = [], None
for n in range(1, 20_001):
    w = t.choose(n)
    if w != last:
        winners.append((n, w))
        last = w
assert [w for _, w in winners] == [t.LOOP, t.HASH, t.SCAN], winners
loop_until, hash_until = winners[1][0], winners[2][0]
assert loop_until == 183 and hash_until == 998

# check the two edges by running the joins, not only by formula
price, rows = t.prices(), t.transfers()
for n, first, second in ((100, t.LOOP, t.HASH), (500, t.HASH, t.SCAN), (2000, t.SCAN, t.HASH)):
    who = set(range(0, n * 100, 100))
    index_of = {id(r): i for i, r in enumerate(rows)}
    match = lambda r: index_of[id(r)] in who
    work = {p: t.run(p, rows, price, match)[1] for p in t.PLANS}
    assert min(work, key=work.get) == first, (n, work)
    assert work[first] < work[second]

for n, w in winners:
    print(f"from {n:>5} rows: {w}")
for n in (20, 182, 183, 500, 997, 998, 2000):
    print(n, {p: round(t.cost(p, n)) for p in t.PLANS})
