"""A rush of jobs against a fixed worker pool. Toy model in steps of a tenth of a second; rates made up."""
STEP = 10                                   # ticks a second
BASE, RUSH, RUSH_FROM, RUSH_TO = 10, 50, 20, 50     # jobs a second, rush from second 20 to 50
PER_WORKER = 5


def run(workers):
    queue, peak, max_wait, empty_at, series = [], 0, 0, None, []
    for tick in range(200 * STEP):
        sec = tick // STEP
        rate = RUSH if RUSH_FROM <= sec < RUSH_TO else BASE
        queue += [tick] * (rate // STEP)
        take = workers * PER_WORKER * (tick + 1) // STEP - workers * PER_WORKER * tick // STEP
        for _ in range(min(take, len(queue))):
            max_wait = max(max_wait, tick - queue.pop(0))
        peak = max(peak, len(queue))
        if tick >= RUSH_TO * STEP and not queue and empty_at is None:
            empty_at = (tick + 1) / STEP
        if (tick + 1) % (5 * STEP) == 0:
            series.append(((tick + 1) // STEP, len(queue)))
    return peak, empty_at, max_wait / STEP, series


print(f"rates base {BASE} rush {RUSH} from {RUSH_FROM} to {RUSH_TO} per worker {PER_WORKER}")
for w in (4, 8):
    peak, empty_at, wait, series = run(w)
    print(f"workers {w}: peak queue {peak}, empty {empty_at - RUSH_TO:.0f} s after the rush, longest wait {wait:.0f} s")
    if w == 4:
        print("series " + " ".join(f"{t}:{n}" for t, n in series if t <= 160))
four, eight = run(4), run(8)
assert four[0] == 900 and round(four[1] - RUSH_TO) == 90 and round(four[2]) == 45
assert eight[0] == 300 and round(eight[1] - RUSH_TO) == 10
