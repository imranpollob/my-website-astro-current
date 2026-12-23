"""Votes weighed by stake in a toy of four validators."""
WEIGHT = {1: 40, 2: 20, 3: 20, 4: 20}
TOTAL = sum(WEIGHT.values())
need = min(w for w in range(TOTAL + 1) if 3 * w > 2 * TOTAL)  # more than two thirds
rest = TOTAL - WEIGHT[1]
assert TOTAL == 100 and need == 67 and rest == 60 < need and 3 * WEIGHT[1] > TOTAL
print(f"weights {' '.join(str(WEIGHT[i]) for i in sorted(WEIGHT))} total {TOTAL}")
print(f"need {need} without V1 {rest}")
