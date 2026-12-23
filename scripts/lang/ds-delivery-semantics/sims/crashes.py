"""A thousand one-coin deposits while the service crashes at random, under each design."""
from _queue import DESIGNS, stress

DEPOSITS, CHANCE, SEED = 1000, 0.05, 7
print(f"deposits {DEPOSITS} crash chance per step 1 in {round(1 / CHANCE)}")
for design in DESIGNS:
    r = stress(design, DEPOSITS, CHANCE, SEED)
    print(f"{design}: balance {r['balance']} lost {r['lost']} paid twice or more {r['twice']} "
          f"extra coins {r['extra']} crashes {r['crashes']} deliveries {r['deliveries']}")

for seed in range(200):
    first = stress("done first", 300, 0.05, seed)
    save = stress("save first", 300, 0.05, seed)
    both = stress("together", 300, 0.05, seed)
    assert first["lost"] > 0 and first["twice"] == 0
    assert save["twice"] > 0 and save["lost"] == 0
    assert both["balance"] == 300 and both["lost"] == both["twice"] == 0
    assert stress("stamp then credit", 300, 0.05, seed)["lost"] > 0
    assert stress("credit then stamp", 300, 0.05, seed)["twice"] > 0
    assert both["crashes"] > 0 and both["deliveries"] > 300
