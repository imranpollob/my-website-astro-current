"""How big: made-up numbers for the example."""
PER_DAY = 200_000      # deposits and withdrawals
PEAK = 10              # busy peak over the average
FAN_IN = 10            # wallets that paid each wallet
HOPS = 5
LOOKUP_US = 100        # one label or history lookup, a tenth of a millisecond

avg = PER_DAY / 86_400
peak = avg * PEAK
layers = [FAN_IN ** h for h in range(1, HOPS + 1)]
total = sum(layers)
seconds = total * LOOKUP_US / 1_000_000
assert 2 < avg < 3 and round(peak) == 23
assert layers[-1] == 100_000 and total == 111_110
assert round(seconds) == 11 and peak * total > 2_000_000
print(f"checks per day {PER_DAY} average {avg:.1f} peak {peak:.0f}")
print("layers", *layers)
print(f"wallets {total} lookup us {LOOKUP_US} seconds {seconds:.1f}")
print(f"peak lookups per second {peak * total / 1e6:.1f} million")
