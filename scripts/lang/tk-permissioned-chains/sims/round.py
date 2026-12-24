"""One QBFT round with five validators, one bank offline, two banks offline, and the growing timeouts."""
import itertools

from _qbft import BANKS, faulty, one_round, quorum

n = len(BANKS)
Q = quorum(n)
assert Q == 4 and faulty(n) == 1
assert 3 * Q >= 2 * n and 3 * (Q - 1) < 2 * n      # Q is the smallest count that is at least two thirds
print(f"validators {n} quorum {Q} faulty {faulty(n)}")

for down in (0, 1, 2):
    # whichever banks are down, the outcome is the same
    results = {one_round(BANKS, set(BANKS) - set(d)) for d in itertools.combinations(BANKS, down)}
    assert len(results) == 1
    prepares, commits, added = results.pop()
    print(f"down {down} prepares {prepares} commits {commits} added {'yes' if added else 'no'}")
    assert added == (down <= 1)

# Besu: the first round waits requesttimeoutseconds (default 1) and each new round waits twice as long
waits = [2 ** k for k in range(10)]
print("waits " + " ".join(map(str, waits)))
total = sum(waits)
print(f"ten failed rounds {total} seconds {total / 60:.0f} minutes")
assert total == 1023

# two quorums of four among five share three, so one liar cannot complete two rival blocks
quorums = list(itertools.combinations(BANKS, Q))
overlap = min(len(set(a) & set(b)) for a, b in itertools.combinations(quorums, 2))
print(f"smallest overlap {overlap}")
assert overlap == 3
for liar in BANKS:
    honest = [b for b in BANKS if b != liar]
    for bits in itertools.product("XY", repeat=len(honest)):    # each honest bank signs only one block
        x = 1 + bits.count("X")
        y = 1 + bits.count("Y")
        assert not (x >= Q and y >= Q)
print("one liar: two rival blocks never both reach the quorum")

# once four have signed block X, a rival Y can collect only the liar and the one honest bank left over
rival = max((n - Q) + 1 for _ in quorums)
assert rival == 2 and rival < Q
print(f"rival block after a commit: at most {rival} signatures")
