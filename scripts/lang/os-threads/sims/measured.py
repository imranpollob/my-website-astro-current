"""Checks what the cards say about the saved one-off measurements in ../measured/."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    rows = [l.split() for l in open(os.path.join(HERE, "..", "measured", name)) if not l.startswith("#")]
    return {int(r[1]): float(r[3]) for r in rows}


V, H = load("verify.txt"), load("hot.txt")
assert 2850 < V[1] < 2950                    # "one thread took about two point nine seconds"
assert 750 < V[4] < 850                      # "four took about eight tenths of a second"
assert V[1] / V[4] > 3.4
assert abs(V[40] / V[4] - 1) < 0.1           # "forty took about the same as four"
assert H[4] > 1.3 * H[2]                     # tiny jobs: four threads slower than two
for n in V:
    print(f"signatures threads {n} ms {V[n]:.1f}")
for n in H:
    print(f"tiny threads {n} ms {H[n]:.1f}")
