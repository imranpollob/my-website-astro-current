"""Split design: the batch is cut into small jobs run by a pool of 32 GPUs."""
from _prover import DEADLINE, PIECES, POOL, delays, levels, run

r = run(1)
ends = r["ends"]


def done_by(level, t):
    return sum(1 for (b, lv, i), e in ends.items() if lv == level and e <= t)


top = len(levels()) - 1
first_wave = done_by(0, 30)
all_small = max(e for (b, lv, i), e in ends.items() if lv == 0)
one_left = ends[(0, top, 0)]
ready = r["posted"][0]
assert first_wave == 32 and all_small == 60 and one_left == 100 and ready == 130
assert DEADLINE - ready == 170                                    # "almost three minutes to spare"

stream = delays(run(1000))
assert max(stream) == 150 and max(stream) < DEADLINE

print(f"pool {POOL} pieces {PIECES}")
print(f"small proofs done at 30 seconds {first_wave}")
print(f"all small proofs done at {all_small}")
print(f"one proof left at {one_left}")
print(f"wrapped and ready at {ready}")
print(f"spare before deadline {DEADLINE - ready}")
for lv in range(1, top + 1):
    print(f"level {lv} done at {max(e for (b, l, i), e in ends.items() if l == lv)}")
print(f"steady stream slowest proof {max(stream)}")
