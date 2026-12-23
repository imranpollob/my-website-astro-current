"""Six buyers pay one shop account; then the shop splits into four tills."""
from _sched import CORES, check, rounds, tx

BUYERS = 6
TILLS = 4
one = [tx(f"buyer{i}", writes=[f"buyer{i}", "shop"]) for i in range(1, BUYERS + 1)]
rs = rounds(one)
check(one, rs)
assert len(rs) == BUYERS and all(len(r) == 1 for r in rs)
assert len(rounds(one, cores=64)) == BUYERS                            # more cores do not help
print(f"one_account buyers {BUYERS} cores {CORES} rounds {len(rs)} busy_cores 1 idle_cores {CORES - 1}")
print(f"one_account cores 64 rounds {len(rounds(one, cores=64))}")

split = [tx(f"buyer{i}", writes=[f"buyer{i}", f"till{(i - 1) % TILLS}"]) for i in range(1, BUYERS + 1)]
rs = rounds(split)
check(split, rs)
assert len(rs) == 2
print(f"four_tills buyers {BUYERS} tills {TILLS} rounds {len(rs)} per_round {' '.join(str(len(r)) for r in rs)}")

# The total is the same, but reading it now means reading every till.
single = BUYERS
tills = [sum(1 for i in range(BUYERS) if i % TILLS == k) for k in range(TILLS)]
assert sum(tills) == single
print(f"tills {' '.join(map(str, tills))} total {sum(tills)}")

# A popular program: every call names the same program, but only reads it, and writes its own user account.
calls = [tx(f"user{i}", writes=[f"user{i}"], reads=["program"]) for i in range(1, BUYERS + 1)]
rs = rounds(calls)
check(calls, rs)
assert len(rs) == 2 and len(rounds(calls, cores=BUYERS)) == 1
print(f"popular_program calls {BUYERS} cores {CORES} rounds {len(rs)} cores {BUYERS} rounds 1")
