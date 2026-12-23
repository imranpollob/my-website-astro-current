"""An indexer in a busy minute: events arrive faster than it can store them."""
CAP = 80                      # events the indexer stores a second
RUSH, RUSH_RATE = 60, 100     # a busy minute
CALM_RATE = 50                # afterwards

backlog, peak, drained = 0, 0, None
for second in range(1, 301):
    backlog += RUSH_RATE if second <= RUSH else CALM_RATE
    backlog -= min(backlog, CAP)
    peak = max(peak, backlog)
    if second > RUSH and backlog == 0 and drained is None:
        drained = second - RUSH
print(f"a rush of {RUSH} s")
print(f"backlog after the busy minute: {peak}")
print(f"spare capacity afterwards: {CAP - CALM_RATE} a second")
print(f"drained {drained} s after the rush ended")
assert peak == (RUSH_RATE - CAP) * RUSH == 1200
assert drained == peak // (CAP - CALM_RATE) == 40
