"""Back-of-envelope numbers for the made-up exchange."""
from _policy import COIN, DAY_CAP, HOUR_CAP, Signer
from _traffic import CUSTOMER_COINS, REQUESTS, day
from _wallets import HOT_TARGET

traffic = day()
assert len(traffic) == REQUESTS
rate = REQUESTS / 86400
out = sum(a for _, _, a in traffic) / COIN
peak = max(sum(a for t, _, a in traffic if t // 3600 == h) for h in range(24)) / COIN
assert rate < 1
assert 1050 < out < 1150                     # "about eleven hundred coins a day"
assert 1.5 < HOT_TARGET / out < 2            # the hot wallet holds "less than two days of payments"
assert peak < HOUR_CAP / COIN and out < DAY_CAP / COIN
print(f"customer coins {CUSTOMER_COINS}")
print(f"requests a day {REQUESTS}")
print(f"requests a second {rate:.2f}")
print(f"coins out a day {out:.0f}")
print(f"busiest hour {peak:.0f}")
