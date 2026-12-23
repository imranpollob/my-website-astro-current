"""One small job of batch 3 crawls. The chain takes proofs in order, so later batches wait."""
from _prover import DEADLINE, run

r = run(12, forced={(3, 0, 0)})
rows = [(b, r["final"][b] - r["sealed"][b], r["posted"][b] - r["sealed"][b], r["final"][b], r["posted"][b]) for b in range(12)]
for b, ready, posted, at_ready, at_posted in rows[2:8]:
    print(f"batch {b} ready after {ready} posted after {posted} ready at {at_ready} posted at {at_posted}")
b3 = rows[3]
held = [b for b, ready, posted, at_ready, at_posted in rows if b > 3 and at_ready < b3[3] and at_posted == b3[4]]
assert held == [4, 5, 6]
assert b3[1] > DEADLINE and rows[4][1] < DEADLINE < rows[4][2]    # batch 4 on time, arrives late
fixed = run(12, forced={(3, 0, 0)}, retry=60)
assert all(fixed["posted"][b] - fixed["sealed"][b] <= DEADLINE for b in range(12))
print(f"held behind batch 3: {' '.join(map(str, held))}")
print(f"with retry batch 3 posted after {fixed['posted'][3] - fixed['sealed'][3]}")
