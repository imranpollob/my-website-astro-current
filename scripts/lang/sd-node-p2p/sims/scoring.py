"""A toy peer scorer. Every weight and threshold here is made up for the example."""

PRUNE, IGNORE = 0.0, -15.0       # below zero leaves the mesh; far below, the peer is ignored
DECAY = 0.8                      # old behaviour fades, so one bad moment is forgiven
KINDS = {
    # per round: (useful blocks first, junk messages, blocks expected but not delivered)
    "honest": (3, 0, 0),
    "slow": (0, 0, 2),
    "spammy": (0, 3, 0),
}


def step(score, useful, junk, late):
    return score * DECAY + useful - 4 * junk - late


scores, history = {k: 0.0 for k in KINDS}, {k: [] for k in KINDS}
for round_ in range(1, 21):
    for kind, (useful, junk, late) in KINDS.items():
        if kind == "spammy" and scores[kind] < IGNORE:
            history[kind].append(scores[kind])      # ignored: nothing more is counted
            continue
        scores[kind] = step(scores[kind], useful, junk, late)
        history[kind].append(scores[kind])

first = lambda kind, limit: next((i + 1 for i, s in enumerate(history[kind]) if s < limit), None)
assert first("honest", PRUNE) is None                     # honest peers are never dropped
assert first("spammy", PRUNE) == 1 and first("spammy", IGNORE) == 2
assert first("slow", PRUNE) == 1                          # slow: out of the mesh ...
assert first("slow", IGNORE) is None                      # ... but not ignored
assert min(history["slow"]) > -10.1

# Reconnecting does not wipe a score: it is kept by peer identity for a while.
remembered = {"spammy": history["spammy"][1]}
assert remembered["spammy"] < IGNORE

# One junk message from a long-good peer: still in the mesh.
good = history["honest"][-1]
assert step(good, 3, 1, 0) > PRUNE

for kind in KINDS:
    print(kind, " ".join(f"{s:.1f}" for s in history[kind][:4]))
print(f"prune_below {PRUNE:.0f} ignore_below {IGNORE:.0f}")
print(f"spammy_left_mesh_round {first('spammy', PRUNE)} ignored_round {first('spammy', IGNORE)}")
