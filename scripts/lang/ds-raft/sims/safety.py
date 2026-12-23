"""Random crashes, restarts, cuts and lost messages: Raft's promises hold, and break without the vote check."""
from _toy import Run

RUNS = 300


def total(vote_check):
    broken, lost_runs, terms, entries = {}, 0, 0, 0
    for seed in range(RUNS):
        run = Run(seed, vote_check=vote_check).go()
        for name, count in run.broken.items():
            broken[name] = broken.get(name, 0) + count
        lost_runs += bool(run.broken["committed entry changed"] or run.broken["new leader missing a committed entry"])
        terms += len(run.leaders)
        entries += len(run.committed)
    return broken, lost_runs, terms, entries


broken, lost, terms, entries = total(True)
assert not any(broken.values()) and lost == 0
assert terms > 3 * RUNS and entries > 10 * RUNS  # the runs really did hold elections and commit blocks
print(f"{RUNS} runs with the vote check: {terms} elections won, {entries} blocks committed")
for name in sorted(broken):
    print(f"  {name}: {broken[name]}")

_, lost_off, _, _ = total(False)
assert lost_off > 0
print(f"{RUNS} runs without the vote check: {lost_off} runs lost a committed block")
