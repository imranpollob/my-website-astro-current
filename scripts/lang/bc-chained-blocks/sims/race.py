"""One run of a toy race: each new block is Mallory's with probability 0.3, else the honest nodes'."""
import random

SHARE = 0.3
EVENTS = 10
rng = random.Random(7)
# Honest chain: blocks 1 to 6. Mallory's copy: block 1 is shared, blocks 2 onward must be made again.
honest, mallory = 6, 1
order = ""
for _ in range(EVENTS):
    if rng.random() < SHARE:
        mallory += 1
        order += "M"
    else:
        honest += 1
        order += "H"
print(f"share {SHARE * 100:.0f}")
print(f"order {order}")
print(f"honest {honest} mallory {mallory}")
# The card states these: ten new blocks, the honest chain at twelve, Mallory's at five.
assert len(order) == 10 and order.count("H") == 6 and order.count("M") == 4
assert (honest, mallory) == (12, 5)

# Bitcoin whitepaper section 11: a slower attacker z blocks behind ever draws level with chance (q/p)^z.
# The card draws only the shape of these bars, one per confirmation of the payment.
catch = [(SHARE / (1 - SHARE)) ** z for z in range(1, 6)]
assert all(b < a / 2 for a, b in zip(catch, catch[1:]))  # drops fast as blocks pile up
print("catch " + " ".join(f"{c:.4f}" for c in catch))
