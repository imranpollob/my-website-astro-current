"""Traffic doubles for ten minutes (batches 20 to 29). No slow jobs, to show capacity alone."""
from _prover import DEADLINE, PIECES, POOL, delays, late, run

N = 80


def pieces(b):
    return 2 * PIECES if 20 <= b < 30 else PIECES


AUTO = dict(step=8, max=64, boot=120, grow_age=180, shrink_age=160, every=60)
fixed = run(N, pieces=pieces)
grown = run(N, pieces=pieces, autoscale=AUTO)
f, a = delays(fixed), delays(grown)
assert len(f) == len(a) == N
assert late(fixed) == 33 and round(max(f) / 60) == 9
assert late(grown) == 8 and grown["peak"] == 64 and max(a) < max(f)
assert f[-1] <= DEADLINE and a[-1] <= DEADLINE                    # both are back under the deadline at the end

print(f"fixed pool {POOL} late {late(fixed)} worst {max(f)}")
print(f"growing pool peak {grown['peak']} late {late(grown)} worst {max(a)} boot {AUTO['boot']} step {AUTO['step']}")
print(f"first late batch {next(i for i, d in enumerate(f) if d > DEADLINE)} last late fixed {max(i for i, d in enumerate(f) if d > DEADLINE)} last late growing {max(i for i, d in enumerate(a) if d > DEADLINE)}")
print("fixed " + " ".join(f"{d:.0f}" for d in f))
print("growing " + " ".join(f"{d:.0f}" for d in a))
