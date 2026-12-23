"""The three candidate plans for "value Alice's transfers", with fresh statistics."""
import _toy as t

price, rows = t.prices(), t.transfers()


def alice(r):
    return r[0] == "Alice"


n = sum(1 for r in rows if alice(r))
assert n == t.ALICE_ROWS == 20 and len(rows) == t.ROWS == 200_000
assert len(price) == 36_500 and t.pages(len(price)) == 365 and t.pages(len(rows)) == 2000

results, work = {}, {}
for plan in t.PLANS:
    results[plan], work[plan] = t.run(plan, rows, price, alice)
    assert work[plan] == t.cost(plan, n), (plan, work[plan], t.cost(plan, n))
# every plan returns the same answer, only the work differs
assert results[t.SCAN] == results[t.HASH] == results[t.LOOP]
assert len(results[t.LOOP]) == 20

fresh = t.estimate(t.analyze(rows, "Alice"), len(rows))
assert fresh == 20 and t.choose(fresh) == t.LOOP
assert work[t.LOOP] < work[t.HASH] < work[t.SCAN]
assert round(work[t.LOOP]) == 160 and round(work[t.HASH]) == 810 and round(work[t.SCAN]) == 4730

for plan in t.PLANS:
    print(f"{plan:16} {work[plan]:>10,.1f}")
print("fresh estimate", fresh, "chooses:", t.choose(fresh))
