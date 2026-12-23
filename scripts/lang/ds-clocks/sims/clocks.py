"""Drift, NTP's step, and timing with a wall clock that jumps.

PHI and STEPT are RFC 5905's constants. Everything else is a made-up example.
"""
PHI = 15e-6                 # RFC 5905: frequency tolerance, 15 parts per million
STEPT_S = 0.125             # RFC 5905: step threshold
DAY_S = 86_400

DRIFT_DAY_S = PHI * DAY_S               # error after one day, uncorrected
APART_DAY_S = 2 * DRIFT_DAY_S           # two clocks drifting opposite ways
DRIFT_WEEK_S = 7 * DRIFT_DAY_S

# A request that really takes 200 ms, while NTP steps the wall clock back 500 ms in the middle.
REQUEST_MS = 200
STEP_MS = -500
assert abs(STEP_MS) / 1000 > STEPT_S        # big enough for NTP to step, not slew
WALL_START_MS = 1_000
MONO_START_MS = 5_000           # a monotonic clock counts from an arbitrary point
SYNC_BEFORE_MS = 500            # card 5: the fraction of a second before NTP steps the clock
SYNC_AFTER_MS = SYNC_BEFORE_MS + STEP_MS
assert SYNC_AFTER_MS >= 0
WALL_END_MS = WALL_START_MS + REQUEST_MS + STEP_MS
WALL_ELAPSED_MS = WALL_END_MS - WALL_START_MS
MONO_ELAPSED_MS = REQUEST_MS

assert round(DRIFT_DAY_S, 1) == 1.3 and round(APART_DAY_S, 1) == 2.6
assert WALL_ELAPSED_MS == -300 and MONO_ELAPSED_MS == 200

if __name__ == "__main__":
    print(f"drift per day {DRIFT_DAY_S:.3f} s, per week {DRIFT_WEEK_S:.3f} s, two clocks apart per day {APART_DAY_S:.3f} s")
    print(f"step threshold {STEPT_S} s")
    print(f"wall elapsed {WALL_ELAPSED_MS} ms, monotonic elapsed {MONO_ELAPSED_MS} ms")
