"""How long the gas in the relayer's key lasts, and what piles up when it runs out."""
from _facts import GAS_TANK_DELIVERIES, MESSAGES_PER_DAY

rate = MESSAGES_PER_DAY / 86400
seconds = GAS_TANK_DELIVERIES / rate
assert 6.5 <= seconds / 60 <= 7.5                      # "about seven minutes"
piled = round(rate * 600)                              # ten more minutes with an empty tank
print(f"gas for {GAS_TANK_DELIVERIES} deliveries lasts {seconds / 60:.1f} minutes")
print(f"waiting after 10 more minutes {piled}")
