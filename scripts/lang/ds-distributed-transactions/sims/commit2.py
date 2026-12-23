"""Toy two-phase commit: one coordinator, two databases, and a coordinator that can die before any step.

Gray and Lamport, "Consensus on Transaction Commit", sections 2 and 3. In the toy, the databases do not ask
each other, and a database that was never asked gives up on its own.
"""

STEPS = ["ask S1", "ask S2", "record commit", "tell S1", "tell S2"]


def run(die_before=None, votes=("yes", "yes"), impatient=None):
    """Returns (state of S1 and S2, did the coordinator record commit). die_before is an index into STEPS.
    impatient is what a prepared database does on its own when it hears nothing: None, "commit" or "abort"."""
    state = {"S1": "working", "S2": "working"}
    recorded = False
    for i, step in enumerate(STEPS):
        if die_before == i:
            break
        if step.startswith("ask"):
            db = step[-2:]
            state[db] = "prepared" if votes[int(db[1]) - 1] == "yes" else "aborted"
        elif step == "record commit":
            if all(s == "prepared" for s in state.values()):
                recorded = True
            else:
                for db in state:
                    state[db] = "aborted"       # one no, and everyone rolls back
                return state, False
        else:
            state[step[-2:]] = "committed"
    for db in state:
        if state[db] == "working":
            state[db] = "aborted"               # never voted, so free to give up
        elif state[db] == "prepared" and impatient:
            state[db] = "committed" if impatient == "commit" else "aborted"
    return state, recorded


def recover(state, recorded):
    """The coordinator comes back, reads its own record, and finishes."""
    return {db: ("committed" if recorded else "aborted") if s == "prepared" else s for db, s in state.items()}


both, one_no = run()[0], run(votes=("yes", "no"))[0]
assert set(both.values()) == {"committed"}
assert set(one_no.values()) == {"aborted"}
print("all yes:", " ".join(f"{k} {v}" for k, v in both.items()))
print("one no:", " ".join(f"{k} {v}" for k, v in one_no.items()))

stuck = {}
for i, step in enumerate(STEPS):
    state, recorded = run(die_before=i)
    waiting = [db for db, s in state.items() if s == "prepared"]
    stuck[step] = len(waiting)
    print(f"coordinator dies before '{step}': waiting with locks {len(waiting)}")
    done = recover(state, recorded)
    assert len(set(done.values())) == 1, "the two always end the same"
    assert "prepared" not in done.values()

# both voted yes and neither has heard anything: this is the blocked case
assert stuck["record commit"] == 2 and stuck["tell S1"] == 2

# a waiting database that guesses can split the pair
for guess in ("commit", "abort"):
    splits = [s for s in (run(die_before=i, impatient=guess)[0] for i in range(len(STEPS))) if len(set(s.values())) == 2]
    assert splits, guess
    print(f"a waiting database that guesses {guess}: {len(splits)} of {len(STEPS)} crash points split the two")
