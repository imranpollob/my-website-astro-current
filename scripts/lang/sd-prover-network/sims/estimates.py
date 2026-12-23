"""Size of the toy problem. All times and counts are made up for the example."""
import _facts
from _prover import COMBINE, DEADLINE, INTERVAL, PIECE, PIECES, WRAP, levels, work

assert round(_facts.AIRBENDER_CHUNK_CYCLES / 1e6) == 4          # "about four million steps"
lv = levels()
combines = sum(a - b for a, b in zip(lv, lv[1:]))
jobs = PIECES + combines + 1
gpu_seconds = work()
gpus = gpu_seconds / INTERVAL
assert lv == [40, 20, 10, 5, 3, 2, 1] and combines == 39 and jobs == 80
assert gpu_seconds == 1620 and gpus == 27 and gpu_seconds / 60 == 27
rounds = len(lv) - 1
ideal = PIECE + rounds * COMBINE + WRAP
assert rounds == 6 and ideal == 120

print(f"batch every {INTERVAL}")
print(f"pieces {PIECES} of {PIECE} seconds")
print(f"combine {COMBINE} wrap {WRAP} deadline {DEADLINE}")
print(f"levels {' '.join(map(str, lv))}")
print(f"combines {combines} rounds {rounds}")
print(f"jobs per batch {jobs}")
print(f"gpu seconds per batch {gpu_seconds}")
print(f"gpus busy on average {gpus:.0f}")
print(f"fastest proof seconds {ideal}")
