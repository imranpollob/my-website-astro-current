"""Workers stop for an hour while jobs keep arriving. How long to clear the backlog? Toy rates."""
ARRIVE, DOWN = 10, 3600                     # jobs a second, seconds stopped


def clear(capacity):
    backlog, t = ARRIVE * DOWN, 0
    while backlog > 0:
        backlog += ARRIVE - capacity
        t += 1
    return t


print(f"arrivals {ARRIVE} a second, stopped {DOWN} s, backlog {ARRIVE * DOWN}")
for cap in (11, 20):
    print(f"capacity {cap} a second: clear after {clear(cap) / 3600:.0f} h")
assert clear(11) == 10 * DOWN and clear(20) == DOWN
# below the arrival rate the backlog only grows
grow = [(8 < ARRIVE) * (ARRIVE - 8) * s for s in (60, 3600, 86400)]
print(f"capacity 8 a second: backlog after 1 min {grow[0]}, 1 h {grow[1]}, 1 day {grow[2]}")
assert grow == sorted(grow) and grow[-1] > grow[0]
