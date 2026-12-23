"""A pool that keeps few idle connections. HTTP/1.1: one connection per call in flight."""
BURSTS, WIDTH = 20, 10
GO_IDLE = 2          # net/http DefaultMaxIdleConnsPerHost


def dials(keep):
    idle, n = 0, 0
    for _ in range(BURSTS):
        reused = min(idle, WIDTH)
        n += WIDTH - reused
        idle = min(keep, idle - reused + WIDTH)   # the burst ends; extra ones are closed
    return n


small, big = dials(GO_IDLE), dials(WIDTH)
print(f"{BURSTS} bursts of {WIDTH} calls: keep {GO_IDLE} -> {small} handshakes, keep {WIDTH} -> {big}")
assert small == 162 and big == 10
