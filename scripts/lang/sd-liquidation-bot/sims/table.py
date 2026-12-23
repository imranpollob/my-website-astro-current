"""Four example loans in a table sorted by trigger price, and how interest moves a trigger."""
from _market import *

LOANS = {"Bob": (4_000, 5_950_00), "Carol": (20_000, 27_000_00), "Alice": (ALICE_ETH, ALICE_DEBT), "Dan": (8_000, 8_000_00)}
NEW = 1_650_00
rows = sorted(LOANS, key=lambda n: -trigger_price(*LOANS[n]))
for n in rows:
    e, d = LOANS[n]
    t = trigger_price(e, d)
    hit = t > NEW
    assert hit == (health(e, d, NEW) < 1)
    print(f"{n} trigger {float(t) / 100:.0f} {'unsafe' if hit else 'safe'} at {NEW // 100}")
assert [n for n in rows if trigger_price(*LOANS[n]) > NEW] == ["Bob", "Carol"]
later = trigger_price(ALICE_ETH, ALICE_DEBT * 101 // 100)   # one percent of interest added
assert later > trigger_price(ALICE_ETH, ALICE_DEBT)
print(f"alice after one percent interest: trigger {float(later) / 100:.0f}")
