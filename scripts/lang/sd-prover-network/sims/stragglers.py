"""One attempt in a hundred runs ten times slower. Compare no retry with a second copy after 60 s."""
import _facts
from _prover import DEADLINE, PIECES, POOL, RETRY_AFTER, SLOW_CHANCE, SLOW_FACTOR, delays, late, median, run

N = 1000
plain = run(N, slow=SLOW_CHANCE)
hedged = run(N, slow=SLOW_CHANCE, retry=RETRY_AFTER)
slow_share = 100 * len(plain["slow_batches"]) / N
late_plain = 100 * late(plain) / N
extra = 100 * (hedged["attempts"] - plain["attempts"]) / plain["attempts"]
assert RETRY_AFTER == _facts.ZKSYNC_FRI_JOB_TIMEOUT
assert plain["attempts"] == 80 * N                                # eighty jobs a batch
assert abs(slow_share - 100 * (1 - 0.99 ** 80)) < 4 and 45 < slow_share < 60     # "about one in two"
assert late_plain > 50                                            # "more than half"
assert late(hedged) == 0 and max(delays(hedged)) <= DEADLINE
assert 0.5 < extra < 1.5                                          # "about one percent more job starts"

print(f"batches {N} pool {POOL} slow chance {SLOW_CHANCE} factor {SLOW_FACTOR}")
print(f"batches with a slow job {len(plain['slow_batches'])}")
print(f"late without retry {late(plain)} median {median(delays(plain))} worst {max(delays(plain))}")
print(f"late with retry at {RETRY_AFTER} {late(hedged)} median {median(delays(hedged))} worst {max(delays(hedged))}")
print(f"extra job starts percent {extra:.1f}")
