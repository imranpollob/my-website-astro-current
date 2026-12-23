"""A toy hour of one coin, a new median for every incoming update (fifty a second): publish every tick, or only on a move past a
threshold or a heartbeat. Checks what a reader is promised."""
from _facts import CLIENTS, HEARTBEAT_S, THRESHOLD_BP, WATCH
from _feed import TICKS_PER_S, path, run

SECONDS = 3600
prices = path(SECONDS)
print(f"ticks {len(prices)}")
counts = {}
for bp in (5, 10, 50):
    s = run(prices, bp)
    assert max(b[0] - a[0] for a, b in zip(s, s[1:])) <= HEARTBEAT_S * TICKS_PER_S
    counts[bp] = len(s)
    beats = sum(r == "heartbeat" for _, _, r in s)
    print(f"threshold {bp / 100:.2f} percent: published {len(s)} heartbeats {beats}")
assert counts[5] > 2 * counts[10] and counts[10] > counts[50] >= SECONDS / HEARTBEAT_S
out = CLIENTS * WATCH * counts[THRESHOLD_BP] / SECONDS
every = CLIENTS * WATCH * len(prices) / SECONDS
assert every == 2_500_000 and out < every / 100
print(f"clients per second every tick {every:.0f}")
print(f"clients per second with the rule {out:.0f}")
