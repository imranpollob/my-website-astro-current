"""A rush of redemptions against a daily payout limit (made-up numbers, in millions of dollars)."""
from collections import deque

NORMAL = 100          # asked on a normal day
RUSH = 10 * NORMAL    # ten times that, all on day one
CAN_PAY = 300         # what the issuer can pay out in one day
assert RUSH == 1000


def run(requests, limit):
    """requests: amounts in arrival order. Tokens wait at the issuer (still backed) until their turn."""
    queue = deque(requests)
    reserve = supply = 10_000
    days = []
    while queue:
        paid = 0
        while queue and paid + queue[0] <= limit:
            n = queue.popleft()
            supply -= n                 # burn
            assert supply <= reserve
            reserve -= n                # then wire
            paid += n
            assert supply <= reserve
        assert paid <= limit and paid > 0
        days.append((paid, sum(queue)))
    assert supply == reserve == 10_000 - sum(requests)
    return days


days = run([10] * 100, CAN_PAY)
assert [p for p, _ in days] == [300, 300, 300, 100] and days[-1][1] == 0
assert sum(p for p, _ in days) == RUSH
for i, (paid, left) in enumerate(days, 1):
    print(f"day {i} paid {paid} waiting {left}")
