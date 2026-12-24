"""Sampling: more samples give better widths, and a sampler in step with periodic work misleads."""
import random

import _toy

# The true shares of CPU time.
truth = {_toy.name(s): ms / _toy.cpu_ms() for s, ms in _toy.CPU}
assert abs(truth["importBlock;checkSigs"] - 0.45) < 1e-9


def guess(n):
    got = _toy.top_edge(_toy.sample_cpu(n))
    return {_toy.name(k): v for k, v in got.items()}


errors = {}
for n in (20, 200, 3000):
    g = guess(n)
    errors[n] = max(abs(g.get(k, 0) - v) for k, v in truth.items())
    sig = g.get("importBlock;checkSigs", 0)
    print(f"samples {n} checkSigs {sig * 100:.1f} truth 45.0 worst_error {errors[n] * 100:.1f}")
# The narration: a few looks can be far off; three thousand come within about two points.
assert errors[20] > 0.10 and errors[20] > errors[200] > errors[3000] and errors[3000] < 0.02
# 99 samples a second for the time the toy CPU spends on 300 blocks: about 3000 samples.
print(f"at_99_per_second {round(99 * _toy.BLOCKS * _toy.cpu_ms() / 1000)}")

# The widest box is the root. The hot spot is the widest box on the top edge.
stacks = _toy.sample_cpu(3000)
inc = {_toy.name(k): v for k, v in _toy.inclusive(stacks).items()}
top = {_toy.name(k): v for k, v in _toy.top_edge(stacks).items()}
assert max(inc, key=inc.get) == "importBlock" and inc["importBlock"] == 1.0
assert max(top, key=top.get) == "importBlock;checkSigs"
assert "importBlock;runTxs" not in top      # runTxs only has boxes above it
for k in sorted(inc):
    print(f"box {k} width {inc[k] * 100:.1f} top {top.get(k, 0) * 100:.1f}")

# Lockstep: a short job that runs for one millisecond at the start of every ten (10 percent of
# the time). A sampler at exactly 100 a second sees it every time, or never.


def share(hz, phase_ms, seconds=30):
    hits = n = 0
    t = phase_ms
    while t < seconds * 1000:
        hits += (t % 10) < 1
        n += 1
        t += 1000 / hz
    return hits / n


always, never, fair = share(100, 0.5), share(100, 5.0), share(99, 0.5)
print(f"tick_job period_ms 10 job_ms 1")
print(f"tick_job truth 10 at_100hz {always * 100:.0f} or {never * 100:.0f} at_99hz {fair * 100:.0f}")
assert always == 1.0 and never == 0.0 and abs(fair - 0.10) < 0.02

# Same width, very different cause: one function called once per block for a long time,
# another called many times for a moment each. A sample cannot tell them apart.
calls = {"write": (1, 10.0), "readState": (_toy.READS_PER_BLOCK, 10.0 / _toy.READS_PER_BLOCK)}
for fn, (n, each) in sorted(calls.items()):
    print(f"calls {fn} per_block {n} each_ms {each:g} total_ms {n * each:g}")
assert abs(calls["write"][0] * calls["write"][1] - calls["readState"][0] * calls["readState"][1]) < 1e-9
w = {_toy.name(k): v for k, v in _toy.top_edge(_toy.sample_cpu(3000)).items()}
assert abs(w["importBlock;write"] - w["importBlock;runTxs;readState"]) < 0.015
