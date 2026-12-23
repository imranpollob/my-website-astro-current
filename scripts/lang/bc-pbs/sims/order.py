"""The same three transactions in two orders: the order alone decides Mallory's profit."""
from itertools import permutations

from _pbs import ARRIVAL, SANDWICH, run_order

honest, alice_honest = run_order(ARRIVAL)
sandwich, alice_sandwich = run_order(SANDWICH)
assert sorted(ARRIVAL) == sorted(SANDWICH), "both orders hold the same transactions"
assert honest == 0, "buy then sell with nobody in between returns exactly what was spent"
assert sandwich == 36
assert alice_honest == 40 and alice_sandwich == 20
valid = [p for p in permutations(ARRIVAL) if p.index("mallory_buy") < p.index("mallory_sell")]
assert max(run_order(p)[0] for p in valid) == sandwich, "the sandwich is the best valid order for Mallory"

print(f"arrival order: Mallory {honest} ETH, Alice {alice_honest} coins")
print(f"sandwich order: Mallory {sandwich} ETH, Alice {alice_sandwich} coins")
