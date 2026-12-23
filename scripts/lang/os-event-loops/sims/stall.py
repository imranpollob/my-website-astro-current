"""One slow job on the loop thread, against the same job handed to another thread. Toy values."""
import random

rng = random.Random(7)
RATE_PER_MS = 1          # 1,000 messages a second
TOTAL_MS = 1000
HANDLE_MS = 0.1
SLOW_AT_MS = 300.0
SLOW_MS = 200.0

arrivals = [i / RATE_PER_MS + rng.uniform(0, 0.5) for i in range(TOTAL_MS * RATE_PER_MS)]


def run(slow_on_loop):
    now, waits = 0.0, []
    done_slow = False
    for t in arrivals:
        if not done_slow and t >= SLOW_AT_MS:
            done_slow = True
            now = max(now, SLOW_AT_MS)
            now += SLOW_MS if slow_on_loop else HANDLE_MS      # offloading costs only the hand-over
        start = max(now, t)
        waits.append(start - t)
        now = start + HANDLE_MS
    return waits


blocked, offloaded = run(True), run(False)
stuck = sum(1 for w in blocked if w > 1.0)
assert 180 <= stuck <= 240                  # "about two hundred messages waited"
assert 199 <= max(blocked) <= 201           # the first one waits about the whole job
assert max(offloaded) < 1.0                 # handed away: nobody waits even a millisecond

print(f"messages_per_second {RATE_PER_MS * 1000}")
print(f"slow_job_ms {SLOW_MS:.0f}")
print(f"waited_over_1ms {stuck}")
print(f"worst_wait_ms {max(blocked):.0f}")
print(f"offloaded_worst_wait_ms {max(offloaded):.1f}")
