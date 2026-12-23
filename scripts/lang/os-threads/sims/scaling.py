"""CPU-bound work (signature checks) on four cores: speed by thread count. Toy model."""
from _sched import CORES, run

assert CORES == 4
COUNTS = [1, 2, 4, 8, 16, 40, 400]
R = {n: run(n) for n in COUNTS}
base = R[1]["rate"]
SPEED = {n: R[n]["rate"] / base for n in COUNTS}

assert abs(SPEED[2] - 2) < 0.01 and abs(SPEED[4] - 4) < 0.01       # one thread per core: twice, four times
assert max(SPEED, key=SPEED.get) == CORES                          # the peak is the core count
assert all(SPEED[n] < SPEED[CORES] for n in COUNTS if n > CORES)   # past it, the line bends down
assert R[4]["switches"] < 10 < 1000 < R[40]["switches"]            # four threads barely switch
longer = R[40]["time"] / R[4]["time"]
assert 1.14 < longer < 1.19                                        # "about a sixth longer"

for n in COUNTS:
    r = R[n]
    print(f"threads {n} time {r['time']} speedup {SPEED[n]:.2f} switches {r['switches']} overhead {r['overhead']}")
print(f"forty_over_four {longer:.3f}")
