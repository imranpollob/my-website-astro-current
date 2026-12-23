"""How many messages wait for finality at any moment."""
from _facts import EPOCH_SLOTS, FINALITY_EPOCHS, MESSAGES_PER_DAY, SLOT_SECONDS

epoch = EPOCH_SLOTS * SLOT_SECONDS
rate = MESSAGES_PER_DAY / 86400
# a block in slot s waits for the next epoch boundary, then two more epochs
waits = [(EPOCH_SLOTS - s) * SLOT_SECONDS + FINALITY_EPOCHS * epoch for s in range(EPOCH_SLOTS)]
mean = sum(waits) / len(waits)
waiting = rate * mean

assert 1 < rate < 1.25                                  # "a little over one a second"
assert 12.8 <= min(waits) / 60 <= 13.5 and 19 <= max(waits) / 60 <= 19.5     # "thirteen to nineteen minutes"
assert round(waiting, -2) == 1100                       # "about eleven hundred"

print(f"messages a day {MESSAGES_PER_DAY}")
print(f"messages a second {rate:.2f}")
print(f"finality wait minutes {min(waits) / 60:.0f} to {max(waits) / 60:.0f}, mean {mean / 60:.1f}")
print(f"waiting for finality {int(round(waiting, -2))}")
