"""Casper FFG as Ethereum runs it: a line-by-line port of weigh_justification_and_finalization
from the consensus specs (phase0/beacon-chain.md). Total stake is 100 units.

Idealised: every vote of an epoch counts by the end of that epoch. A vote's source is the
justified checkpoint the chain holds when the epoch starts, and its target is that epoch's checkpoint.
Card epoch 1 is spec epoch 10 here, after nine healthy epochs.
"""
TOTAL = 100
BASE = 9  # card epoch n is spec epoch n + BASE


def new_state():
    return {"bits": [0, 0, 0, 0], "prev_j": 0, "cur_j": 0, "final": 0, "just": {0}}


def weigh(state, current_epoch, previous_target, current_target):
    previous_epoch = current_epoch - 1
    old_previous = state["prev_j"]
    old_current = state["cur_j"]
    state["prev_j"] = state["cur_j"]
    state["bits"][1:] = state["bits"][:3]
    state["bits"][0] = 0
    if previous_target * 3 >= TOTAL * 2:
        state["cur_j"] = previous_epoch
        state["bits"][1] = 1
        state["just"].add(previous_epoch)
    if current_target * 3 >= TOTAL * 2:
        state["cur_j"] = current_epoch
        state["bits"][0] = 1
        state["just"].add(current_epoch)
    bits = state["bits"]
    if all(bits[1:4]) and old_previous + 3 == current_epoch:
        state["final"] = old_previous
    if all(bits[1:3]) and old_previous + 2 == current_epoch:
        state["final"] = old_previous
    if all(bits[0:3]) and old_current + 2 == current_epoch:
        state["final"] = old_current
    if all(bits[0:2]) and old_current + 1 == current_epoch:
        state["final"] = old_current


def run(shares):
    """shares: card epoch -> percent of stake voting in it. Returns one row per card epoch."""
    state = new_state()
    votes = {e: TOTAL for e in range(2, BASE + 2)}  # warm up, ends with card epoch 1
    votes.update({n + BASE: s for n, s in shares.items()})
    rows = []
    for epoch in sorted(votes):
        source = state["cur_j"]
        weigh(state, epoch, votes.get(epoch - 1, TOTAL), votes[epoch])
        n = epoch - BASE
        if n >= 1:
            rows.append({"epoch": n, "share": votes[epoch], "source": source - BASE,
                         "justified": sorted(e - BASE for e in state["just"] if e - BASE >= 1),
                         "final": state["final"] - BASE})
    return rows


SHARES = {2: 80, 3: 60, 4: 75, 5: 80}
ROWS = run(SHARES)
BY = {r["epoch"]: r for r in ROWS}

# Epoch 2: one -> two justifies checkpoint 2 and finalizes checkpoint 1.
assert BY[1]["justified"] == [1] and BY[1]["final"] == 0
assert BY[2]["source"] == 1 and BY[2]["justified"] == [1, 2] and BY[2]["final"] == 1
# Epoch 3: below two thirds, nothing changes.
assert BY[3]["share"] * 3 < TOTAL * 2 and BY[3]["justified"] == [1, 2] and BY[3]["final"] == 1
# Epoch 4: the link skips 3. Four is justified, two is still not finalized.
assert BY[4]["source"] == 2 and BY[4]["justified"] == [1, 2, 4] and BY[4]["final"] == 1
# Epoch 5: four -> five finalizes four (and so everything before it on its chain).
assert BY[5]["source"] == 4 and BY[5]["justified"] == [1, 2, 4, 5] and BY[5]["final"] == 4
assert 3 not in BY[5]["justified"]

# Healthy chain: each epoch finalizes the checkpoint before it.
assert all(r["final"] == r["epoch"] - 1 for r in run({2: 80, 3: 80, 4: 80}))
# Stalled: with six in ten voting, finality never moves.
assert all(r["final"] == 0 for r in run({n: 60 for n in range(2, 9)}))  # not even checkpoint 1

if __name__ == "__main__":
    for r in ROWS:
        print(f"epoch {r['epoch']}: {r['share']}% vote, source {r['source']}, justified {r['justified']}, finalized up to {r['final']}")
