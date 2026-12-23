"""Figures quoted from sources (not simulated), with the sums the cards make from them.

Richmond Fed Economic Brief 22-24 (July 2022): UST about 18 billion dollars at its peak, 16 billion of
it in Anchor, which paid 19.5 percent; LUNA supply 0.4 billion on 10 May 2022, 32.0 billion on 12 May.
Federal Reserve FEDS note, February 2024: on 10 March 2023 Circle said 3.3 billion dollars of about
40 billion in USDC reserves were stuck at Silicon Valley Bank; USDC fell under 90 cents on secondary
markets and recovered over three days.
"""
UST_PEAK, IN_ANCHOR, ANCHOR_RATE = 18, 16, 19.5
LUNA_BEFORE, LUNA_AFTER = 0.4, 32.0
STUCK, RESERVES, DAYS = 3.3, 40, 3
TERRA_YEAR, CIRCLE_YEAR = 2022, 2023          # May 2022 and March 2023

times = round(LUNA_AFTER / LUNA_BEFORE)
assert times == 80
assert IN_ANCHOR / UST_PEAK > 0.85 and ANCHOR_RATE < 20
assert 0.08 < STUCK / RESERVES < 0.09
print(f"terra peak {UST_PEAK} anchor {IN_ANCHOR} rate {ANCHOR_RATE}")
print(f"luna before {LUNA_BEFORE} after {LUNA_AFTER} times {times}")
print(f"circle stuck {STUCK} of {RESERVES} floor 90 days {DAYS}")
print(f"years terra {TERRA_YEAR} circle {CIRCLE_YEAR}")
