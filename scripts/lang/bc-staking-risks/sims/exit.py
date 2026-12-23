"""The exit queue as a toy, after electra compute_exit_epoch_and_update_churn: each epoch has a fixed
budget, and whoever does not fit waits for a later one. The real budget depends on the fork and the
total stake, so the toy budget is two validators per epoch."""
from _spec import SLASHINGS_VECTOR, WITHDRAW_DELAY, days

BUDGET = 2
queue = [f"V{i}" for i in range(1, 8)] + ["Alice"]
exit_epoch = {name: i // BUDGET + 1 for i, name in enumerate(queue)}
assert exit_epoch["V1"] == 1 and exit_epoch["Alice"] == 4
for name, e in exit_epoch.items():
    print(f"{name} leaves in epoch {e}")

hours = days(WITHDRAW_DELAY) * 24
assert 27 < hours < 28 and 36 < days(SLASHINGS_VECTOR) < 37
print(f"then at least {WITHDRAW_DELAY} epochs = {hours:.1f} hours before the ether can move")
print(f"if slashed, at least {SLASHINGS_VECTOR} epochs = {days(SLASHINGS_VECTOR):.1f} days")
