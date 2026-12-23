"""Hot, warm and cold balances over 60 made-up days. Every refill is approved by a person.
The hot wallet pays out far more than comes into it: most deposits are swept to cold storage."""
import random

from _traffic import CUSTOMER_COINS
from _wallets import HOT_LOW, HOT_TARGET, WARM_LOW, WARM_TARGET

MOST_OUT = 80                         # most coins paid out in one hour
APPROVAL_HOURS, COLD_HOURS = 2, 24
rng = random.Random(7)

hot, warm = HOT_TARGET, WARM_TARGET
cold = CUSTOMER_COINS - hot - warm
owed = CUSTOMER_COINS
warm_wait = cold_wait = None          # hours until people finish the move
refills = cold_refills = waited = 0
lowest = hot
for hour in range(60 * 24):
    out = rng.randint(10, MOST_OUT)
    to_hot, to_cold = rng.randint(0, 15), rng.randint(0, 70)
    hot, cold, owed = hot + to_hot, cold + to_cold, owed + to_hot + to_cold
    if out <= hot:
        hot -= out
        owed -= out
    else:
        waited += 1
    lowest = min(lowest, hot)
    if hot < HOT_LOW and warm_wait is None:
        warm_wait = APPROVAL_HOURS
    if warm_wait is not None:
        warm_wait -= 1
        if warm_wait == 0:
            move = min(warm, HOT_TARGET - hot)
            hot, warm, warm_wait = hot + move, warm - move, None
            refills += 1
    if warm < WARM_LOW and cold_wait is None:
        cold_wait = COLD_HOURS
    if cold_wait is not None:
        cold_wait -= 1
        if cold_wait == 0:
            move = WARM_TARGET - warm
            warm, cold, cold_wait = warm + move, cold - move, None
            cold_refills += 1
    assert 0 <= hot <= HOT_TARGET + 15 and warm >= 0 and cold >= 0
    assert hot + warm + cold == owed
assert waited == 0                    # no payment ever waited for a refill
assert lowest >= HOT_LOW - APPROVAL_HOURS * MOST_OUT
assert 0 < cold_refills < refills     # "cold refills warm, rarely"
assert HOT_TARGET / CUSTOMER_COINS == 0.02
print(f"start hot {HOT_TARGET} warm {WARM_TARGET} cold {CUSTOMER_COINS - HOT_TARGET - WARM_TARGET}")
print(f"hot refilled below {HOT_LOW}, lowest seen {lowest}")
print(f"warm refills {refills} cold refills {cold_refills} waited {waited}")
