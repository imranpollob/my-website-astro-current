"""A toy pool of three nodes behind a load balancer. Heights and delays are made up.

The snapshot (N1 and N2 at block 1000, N3 at block 997, Alice's transaction in block 999) drives the walk
cards. The run of 1000 calls counts how often the block number one app sees goes backwards.
"""
import random

NODES = ("N1", "N2", "N3")
HEADS = {"N1": 1000, "N2": 1000, "N3": 997}
TX_BLOCK = 999

BLOCK_SECONDS = 12
DELAY = {"N1": (0.0, 1.0), "N2": (0.0, 1.0), "N3": (5.0, 40.0)}   # seconds a new block takes to reach each node
CALLS = 1000
GAP_SECONDS = 2


# ---------- the snapshot ----------
def lookup(node, pool):
    """eth_getTransactionByHash on one node: in a canonical block, else pending in its pool, else null."""
    if HEADS[node] >= TX_BLOCK:
        return TX_BLOCK
    return "pending" if node in pool else None


def at_block(order, wanted):
    """Ask nodes in turn for state at block `wanted`; a node that lacks the block answers with an error."""
    errors = []
    for node in order:
        if HEADS[node] >= wanted:
            return node, errors
        errors.append(node)
    return None, errors


def check_snapshot():
    first, second = HEADS["N1"], HEADS["N3"]
    assert second < first
    print("snapshot: call one N1", first, "call two N3", second, "| went backwards")

    pool = {"N1"}                                    # sent through N1, not yet gossiped on
    before = {n: HEADS[n] for n in NODES}
    HEADS.update({"N1": 998, "N2": 998})             # before block 999 exists
    assert lookup("N1", pool) == "pending" and lookup("N3", pool) is None
    print("just sent: N1 pending, N3 null")
    HEADS.update(before)
    assert lookup("N1", pool) == TX_BLOCK and lookup("N3", set()) is None
    print("after block", TX_BLOCK, ": N1 shows block", TX_BLOCK, ", N3 null")

    node, errors = at_block(["N3", "N2"], first)
    assert node == "N2" and errors == ["N3"]
    print("asked at block", first, ": N3 error, N2 answers")


# ---------- the run ----------
def schedule(rng):
    """For each node, when each block arrives (blocks arrive in order)."""
    blocks = int(CALLS * GAP_SECONDS / BLOCK_SECONDS) + 10
    out = {}
    for node in NODES:
        lo, hi = DELAY[node]
        times, last = [], 0.0
        for b in range(blocks):
            last = max(last, b * BLOCK_SECONDS + rng.uniform(lo, hi))
            times.append(last)
        out[node] = times
    return out


def head(times, now):
    return sum(1 for t in times if t <= now) - 1


def run(route, seed=7):
    """Return (answers, errors) for one app making CALLS calls under a routing rule."""
    arrive = schedule(random.Random(seed))
    pick = random.Random(seed + 1)
    answers, errors, seen = [], 0, 0
    for i in range(CALLS):
        now = 60 + i * GAP_SECONDS
        heads = {n: head(arrive[n], now) for n in NODES}
        if route == "random":
            answer = heads[pick.choice(NODES)]
        elif route == "sticky":
            answer = heads["N3"]                     # even the slowest node never goes back
        else:                                        # at least the highest block seen so far
            node = pick.choice(NODES)
            if heads[node] < seen:
                errors += 1
                node = next(n for n in NODES if heads[n] >= seen)
            answer = heads[node]
        seen = max(seen, answer)
        answers.append(answer)
    return answers, errors


def backwards(answers):
    return sum(1 for a, b in zip(answers, answers[1:]) if b < a)


RANDOM = backwards(run("random")[0])
STICKY = backwards(run("sticky")[0])
FLOOR_ANSWERS, FLOOR_ERRORS = run("floor")
FLOOR = backwards(FLOOR_ANSWERS)


def main():
    check_snapshot()
    print("calls", CALLS)
    print("random routing, went backwards", RANDOM)
    print("sticky routing, went backwards", STICKY)
    print("remember highest block, went backwards", FLOOR, "after", FLOOR_ERRORS, "refused calls")
    assert RANDOM > 0 and STICKY == 0 and FLOOR == 0
    # the sticky node dies and the app moves to a slower one
    assert HEADS["N3"] < HEADS["N1"]
    print("sticky node N1 dies, next call N3:", HEADS["N1"], "then", HEADS["N3"])


if __name__ == "__main__":
    main()
