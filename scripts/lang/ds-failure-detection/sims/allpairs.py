"""Heartbeat messages in one period: everyone to everyone, against SWIM-style one probe each.

Toy model, no loss. All-to-all: every member sends a heartbeat to every other member.
Probe style: every member pings one other member and gets one ack back.
"""


def all_to_all(n):
    return sum(n - 1 for _ in range(n))


def probing(n):
    return n * 2  # one ping out, one ack back, per member


for n in (10, 100, 1000, 10000):
    a, p = all_to_all(n), probing(n)
    print(f"members {n}: all-to-all {a}, one probe each {p}, per member {a // n} against {p // n}")

assert all_to_all(10) == 90 and all_to_all(100) == 9900 and all_to_all(1000) == 999000
# ten times the members, about a hundred times the heartbeats
assert 99 < all_to_all(10000) / all_to_all(1000) < 101
assert probing(10000) / probing(1000) == 10
