"""A one day cut on a most-work chain: both sides keep mining, healing drops one branch."""
from _chains import SHARE_A, SHARE_B, pow_cut

r = pow_cut()
assert r["A"] > 0 and r["B"] > 0                     # both sides stayed available
assert r["winner"] == "A" and r["dropped"] == r["B"]
confirmations = r["B"]                               # a payment in side B's first block, buried by the rest
assert confirmations >= 6
runs = 1000
b_wins = sum(pow_cut(seed)["winner"] == "B" for seed in range(runs))
assert b_wins < runs // 50                           # the side with more power almost always wins
print(f"cut 60/40 for a day: A mines {r['A']}, B mines {r['B']}")
print(f"heal: B drops {r['dropped']} blocks; payment in B's first block had {confirmations} confirmations")
print(f"side B ends with more blocks in {b_wins} of {runs} seeded runs")
