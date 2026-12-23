"""Two linked columns: fresh statistics, and still a bad row estimate."""
import _toy as t

price, rows = t.prices(), list(t.transfers())
USDC, HOT = 3, "hot wallet"
# (sender, token) columns for a second query. The hot wallet sends 1 transfer in 100,
# USDC is 1 transfer in 20, and 9 in 10 of the hot wallet's transfers are USDC.
n = len(rows)
hot = [i for i in range(n) if i % 100 == 0]
assert len(hot) == 2000
hot_usdc = hot[: len(hot) * 9 // 10]
others = [i for i in range(n) if i % 100 != 0]
usdc = set(hot_usdc) | set(others[: n // 20 - len(hot_usdc)])
assert len(usdc) == 10_000
hot_set = set(hot)
table = [(HOT if i in hot_set else "other",
          USDC if i in usdc else (rows[i][1] if rows[i][1] != USDC else 4),
          rows[i][2]) for i in range(n)]

share_hot = sum(r[0] == HOT for r in table) / n
share_usdc = sum(r[1] == USDC for r in table) / n
assert share_hot == 0.01 and share_usdc == 0.05
guess = round(share_hot * share_usdc * n)


def both(r):
    return r[0] == HOT and r[1] == USDC


real = sum(map(both, table))
assert guess == 100 and real == 1800 and real == 18 * guess

picked = t.choose(guess)
work = {p: t.run(p, table, price, both)[1] for p in t.PLANS}
best = min(work, key=work.get)
assert picked == t.LOOP and best == t.SCAN and t.choose(real) == t.SCAN
assert 3 < work[picked] / work[best] < 3.1

print("share of hot wallet", share_hot, "share of USDC", share_usdc)
print("guess", guess, "real", real)
for p in t.PLANS:
    print(f"real work {p:16} {work[p]:>9,.0f}")
print("picked:", picked, "best:", best, f"{work[picked] / work[best]:.1f} times")
