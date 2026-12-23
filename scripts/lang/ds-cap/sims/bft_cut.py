"""A chain that commits only with more than two thirds of the voting power, under a cut."""
from _chains import ALT_A, ALT_B, SHARE_A, SHARE_B, can_commit

assert not can_commit(SHARE_A) and not can_commit(SHARE_B)      # 60/40: both sides stop
assert can_commit(ALT_A) and not can_commit(ALT_B)              # 70/30: only the big side carries on
for a in range(101):                                            # no split ever lets both sides commit
    assert not (can_commit(a) and can_commit(100 - a))
print("60/40 cut: side A commits", can_commit(SHARE_A), ", side B commits", can_commit(SHARE_B))
print(f"{ALT_A}/{ALT_B} cut: side A commits", can_commit(ALT_A), ", side B commits", can_commit(ALT_B))
print("splits where both sides commit: 0 of 101")
