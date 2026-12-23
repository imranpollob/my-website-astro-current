"""Protocol constants the cards state, from the consensus specs (current fork on mainnet: Fulu).

phase0: SLOT_DURATION_MS 12000, SLOTS_PER_EPOCH 32, EPOCHS_PER_SLASHINGS_VECTOR 8192.
electra: MIN_ACTIVATION_BALANCE 32 ETH, MAX_EFFECTIVE_BALANCE_ELECTRA 2048 ETH,
         MIN_SLASHING_PENALTY_QUOTIENT_ELECTRA 4096.
"""
SLOT_SECONDS, SLOTS_PER_EPOCH, SLASH_EPOCHS = 12, 32, 8192
MIN_ETH, MAX_ETH, QUOTIENT = 32, 2048, 4096
ENERGY_CUT = "99.95"        # percent, as stated on ethereum.org/roadmap/merge/ (not computed)

epoch_seconds = SLOT_SECONDS * SLOTS_PER_EPOCH
epoch_minutes = epoch_seconds / 60
exit_days = SLASH_EPOCHS * epoch_seconds / 86400
assert epoch_seconds == 384 and epoch_minutes == 6.4
assert 36 < exit_days < 37 and 18 < exit_days / 2 < 19
assert MIN_ETH / QUOTIENT == 0.0078125

print(f"slot seconds {SLOT_SECONDS}")
print(f"slots per epoch {SLOTS_PER_EPOCH}")
print(f"epoch minutes {epoch_minutes}")
print(f"stake min {MIN_ETH} max counted {MAX_ETH}")
print(f"energy cut percent {ENERGY_CUT}")
print(f"exit days {exit_days:.1f} halfway {exit_days / 2:.1f}")
