"""Back-of-envelope sizes for one slot. The inputs are made up; the slot length is the 12 s of mainnet
(SLOT_DURATION_MS in the consensus config, at the time of writing)."""
BUNDLES, PENDING, SIM_MS, SLOT_S, SMALL = 400, 2000, 1, 12, 30

one_pass = (BUNDLES + PENDING) * SIM_MS / 1000
sets = 2 ** SMALL
assert one_pass == 2.4 and one_pass < SLOT_S
assert sets > 1_000_000_000
print(f"bundles {BUNDLES} pending {PENDING} sim_ms {SIM_MS} slot_s {SLOT_S}")
print(f"one_pass_s {one_pass} core")
print(f"sets_of {SMALL} bundles {sets}")
