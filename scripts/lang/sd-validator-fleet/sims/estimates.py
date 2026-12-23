"""How big the toy fleet is, and an hour offline against one lone double signature."""
from _spec import (EPOCH_SECONDS, FLEET, GWEI, NETWORK_ETH, SLASHINGS_VECTOR, SLOT_SECONDS, SLOTS_PER_EPOCH,
                   STAKE, behind_per_epoch, correlation, eth, first_cut, offline_penalty, slashed_behind)

stake = FLEET * STAKE // GWEI
votes_per_second = FLEET / EPOCH_SECONDS          # each validator attests once per epoch
votes_per_slot = FLEET / SLOTS_PER_EPOCH
slots_per_day = 86_400 // SLOT_SECONDS
blocks_per_day = slots_per_day * stake / NETWORK_ETH
assert stake == 320_000 and EPOCH_SECONDS == 384
assert round(votes_per_second) == 26 and 312 <= votes_per_slot <= 313 and round(blocks_per_day) == 66
print(f"network staked {NETWORK_ETH} eth (made up)")
print(f"our validators {FLEET} stake {stake} eth")
print(f"epoch {EPOCH_SECONDS} s; votes a second {votes_per_second:.1f}; votes a slot {votes_per_slot:.1f}")
print(f"our blocks a day {blocks_per_day:.1f}")
print(f"our share of the network {100 * stake / NETWORK_ETH:.2f}%")

hour = 3600 / EPOCH_SECONDS * behind_per_epoch()
lone = slashed_behind(STAKE)
ratio_hours = lone / hour
assert first_cut() == 7_812_500 and eth(correlation(STAKE)) < 0.0001
assert 0.00014 < eth(hour) < 0.00016              # "about 0.00015"
assert 0.135 < eth(lone) < 0.145                  # "about 0.14"
assert 850 < ratio_hours < 950                    # "about nine hundred hours"
assert 36 < SLASHINGS_VECTOR * EPOCH_SECONDS / 86_400 < 37
print(f"offline penalty per epoch {offline_penalty()} gwei; behind per epoch {behind_per_epoch()} gwei")
print(f"one hour offline: behind {eth(hour):.5f} eth")
print(f"one lone double signature: first cut {eth(first_cut()):.4f}, second {eth(correlation(STAKE)):.4f}, behind {eth(lone):.3f} eth")
print(f"one lone double signature = {ratio_hours:.0f} hours offline")
