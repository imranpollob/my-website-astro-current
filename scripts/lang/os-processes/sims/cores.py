"""A toy round-robin scheduler: N1's four threads on two cores, one of them waiting for a quiet peer."""
THREADS = ["peers", "import", "wallets", "database"]
CORES = 2
BLOCKS_AT = 3                      # the peer thread asks to read, and nothing has arrived
WAKES_AT = 5                       # its bytes arrive


def run(ticks):
    queue = ["peers", "import", "wallets", "database"]
    history = []
    for t in range(ticks):
        ready = [n for n in queue if not (n == "peers" and BLOCKS_AT <= t < WAKES_AT)]
        now = ready[:CORES]
        history.append(now)
        for n in now:              # to the back of the line
            queue.remove(n)
            queue.append(n)
    return history


h = run(8)
assert any("peers" in tick for tick in h[:BLOCKS_AT])          # it took turns before it asked
assert all("peers" not in tick for tick in h[BLOCKS_AT:WAKES_AT])   # asleep: no core at all
assert any("peers" in tick for tick in h[WAKES_AT:])            # awake: takes its turn again
assert all(len(tick) == CORES for tick in h)                   # more threads than cores: they take turns
assert {n for tick in h for n in tick} == set(THREADS)
for t, tick in enumerate(h):
    print(f"tick {t} {' '.join(tick)}")
