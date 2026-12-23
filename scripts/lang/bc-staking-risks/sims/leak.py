"""The inactivity leak (bellatrix get_inactivity_penalty_deltas, altair process_inactivity_updates),
for a validator that stays offline, with effective balance stepping down as the balance falls.
The epoch timing of justification is simplified: finality returns once voters hold two thirds."""
from _spec import (EJECTION, GWEI, LEAK_QUOTIENT, MIN_EPOCHS_TO_LEAK, SCORE_BIAS, days)

FULL = 32 * GWEI
PER_DAY = 225
assert days(PER_DAY) == 1.0


def step(balance: int, effective: int) -> int:
    """process_effective_balance_updates: a quarter ETH down, one and a quarter up."""
    quarter = GWEI // 4
    if balance + quarter < effective or effective + quarter * 5 < balance:
        return min(balance - balance % GWEI, FULL)
    return effective


def offline(epochs: int):
    """Balance and effective balance after this many epochs of leak with no vote."""
    balance, effective, score = FULL, FULL, 0
    for _ in range(epochs):
        score += SCORE_BIAS
        balance -= effective * score // (SCORE_BIAS * LEAK_QUOTIENT)
        effective = step(balance, effective)
    return balance, effective


def lost(epochs: int) -> float:
    return 1 - offline(epochs)[0] / FULL


assert MIN_EPOCHS_TO_LEAK == 4                                   # the leak starts past this finality delay
table = {d: lost(d * PER_DAY) for d in (1, 7, 14, 21)}
assert 0.065 < table[7] < 0.075 and 0.24 < table[14] < 0.26      # "about seven percent", "about a quarter"
assert table[1] < 0.002
assert 3 < table[14] / table[7] < 4                              # twice as long, well over three times the loss
assert 3 < table[2 * 7] / table[7] and table[21] > 0.4
for d, v in table.items():
    print(f"offline in a leak {d:2d} days: lost {100 * v:.1f}% of 32")

# 40 of 100 validators offline, as in the finality short. Online validators lose nothing to the leak.
online_total = 60 * FULL
balance, effective, score, epochs, marks = FULL, FULL, 0, 0, []
while online_total * 3 < (online_total + 40 * effective) * 2:
    score += SCORE_BIAS
    balance -= effective * score // (SCORE_BIAS * LEAK_QUOTIENT)
    effective = step(balance, effective)
    epochs += 1
share = online_total / (online_total + 40 * effective)
assert effective == 24 * GWEI and share >= 2 / 3 and effective > EJECTION
return_day = round(days(epochs))
assert return_day == 13                                          # "about thirteen days"
assert 2900 < epochs < 3000 and 0.22 < 1 - balance / FULL < 0.24
print(f"40% offline: two thirds again after {epochs} epochs of leak = {days(epochs):.1f} days")
print(f"offline lost {100 * (1 - balance / FULL):.1f}%, effective 32 to {effective // GWEI}, online share 60% to {100 * share:.1f}%")


def share_at(day: float) -> float:
    e = offline(round(day * PER_DAY))[1]
    return online_total / (online_total + 40 * e)


SHOWN_DAYS = (0, 5, 9, 12)
for d in SHOWN_DAYS:
    print(f"day {d:2d}: offline counts {offline(d * PER_DAY)[1] // GWEI} ETH each, online share {100 * share_at(d):.1f}%")
assert [share_at(d) < 2 / 3 for d in SHOWN_DAYS] == [True] * len(SHOWN_DAYS)
