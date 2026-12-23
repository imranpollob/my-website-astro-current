"""How long to wait before sending a second copy."""
from _prover import PIECE, SLOW_CHANCE, late, run

N = 1000
BASE = 80 * N
results = {}
for wait in (20, 60, 120):
    r = run(N, slow=SLOW_CHANCE, retry=wait)
    results[wait] = (100 * (r["attempts"] - BASE) / BASE, late(r), r["busy"] / N)
    print(f"wait {wait} extra starts percent {results[wait][0]:.0f} late {results[wait][1]} gpu seconds per batch {results[wait][2]:.0f}")
assert 20 < PIECE                                                 # the eager timeout is under a healthy job
assert 45 < results[20][0] < 60                                   # "half as many jobs again"
assert results[60][0] < 2 and results[60][1] == 0
assert results[120][1] == 41                                      # "forty one in a thousand"
