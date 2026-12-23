"""A what-if: a bug in one client makes every validator on it, across the whole network, sign two
different votes. The second cut counts all of them (electra process_slashings)."""
from _spec import FLEET, GWEI, STAKE, TOTAL, correlation, eth

for share in (10, 30, 33, 34, 60):
    lost = correlation(TOTAL * share // 100)
    print(f"client runs {share}% of all stake: second cut {eth(lost):.1f} of 32")
assert round(eth(correlation(TOTAL // 10)), 1) == 9.6 and round(eth(correlation(TOTAL * 3 // 10)), 1) == 28.8
assert correlation(TOTAL * 6 // 10) == STAKE and correlation(TOTAL * 34 // 100) == STAKE

# our fleet, all on one client that runs 60% of the network, or split in four
all_in = FLEET * correlation(TOTAL * 6 // 10)
quarter = (FLEET // 4) * correlation(TOTAL * 6 // 10)
assert all_in == FLEET * STAKE and quarter * 4 == all_in
print(f"all {FLEET} on the 60% client: second cut {all_in // GWEI} eth")
print(f"one quarter of the fleet on it: second cut {quarter // GWEI} eth")
