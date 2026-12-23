"""Two thirds of the stake justifies a checkpoint; a justified child then finalizes it. A toy with 9 equal stakes."""

SLOT_SECONDS = 12      # ethereum.org proof of stake page
SLOTS = 32             # per epoch
STAKE = {f"V{i}": 32 for i in range(1, 10)}


def supermajority(voters) -> bool:
    return 3 * sum(STAKE[v] for v in voters) >= 2 * sum(STAKE.values())


def run(votes_per_epoch):
    """votes_per_epoch[i] votes for the link from checkpoint i to checkpoint i + 1; checkpoint 0 is justified."""
    justified, finalized = {0}, set()
    for i, voters in enumerate(votes_per_epoch):
        if i in justified and supermajority(voters):
            justified.add(i + 1)
            finalized.add(i)
    return justified, finalized


VOTERS = [f"V{i}" for i in range(1, 8)]            # 7 of 9
assert not supermajority(VOTERS[:5]) and supermajority(VOTERS[:6])
assert run([VOTERS])[0] == {0, 1}                  # one vote: checkpoint 1 is justified
assert 1 not in run([VOTERS])[1]                   # but not yet final
assert 1 in run([VOTERS, VOTERS])[1]               # the next justified checkpoint finalizes it
assert SLOT_SECONDS * SLOTS == 384                 # one epoch, 6.4 minutes

if __name__ == "__main__":
    print(f"epoch: {SLOTS} slots of {SLOT_SECONDS} s = {SLOT_SECONDS * SLOTS / 60} minutes")
    print("6 of 9 is two thirds, 5 of 9 is not")
