"""Two rival blocks, Bob's and Carol's: which of them can gather a quorum?"""
from itertools import product
from _quorum import yes_votes, names


def show(tag, choice, liars, q):
    bob, carol = yes_votes(choice, liars, "Bob"), yes_votes(choice, liars, "Carol")
    res = ["passes" if len(v) >= q else "fails" for v in (bob, carol)]
    print(f"{tag}: q {q} bob {names(bob)} {res[0]} carol {names(carol)} {res[1]}")
    return [r == "passes" for r in res]


# Quorum of two, everyone votes once, nobody lies: both blocks pass.
assert show("small", {1: "Bob", 2: "Bob", 3: "Carol", 4: "Carol"}, [], 2) == [True, True]

# Quorum of four, V4 silent.
silent = {1: "Bob", 2: "Bob", 3: "Bob"}
assert len(yes_votes(silent, [], "Bob")) == 3 < 4
print("all: q 4 bob V1 V2 V3 fails, V4 silent")

# Quorum of three, Mallory's V4 votes for both.
assert show("walk", {1: "Bob", 2: "Bob", 3: "Carol"}, [4], 3) == [True, False]
# No split of the honest votes lets both pass.
for c in product(["Bob", "Carol"], repeat=3):
    choice = dict(zip((1, 2, 3), c))
    assert sum(len(yes_votes(choice, [4], b)) >= 3 for b in ("Bob", "Carol")) <= 1
print("walk: no split of V1 V2 V3 passes both")

# Three validators, V3 is Mallory's, V1 and V2 have not heard each other.
assert show("three", {1: "Bob", 2: "Carol"}, [3], 2) == [True, True]
# Too many liars for four validators.
assert show("liars", {1: "Bob", 2: "Carol"}, [3, 4], 3) == [True, True]
# Two silent instead: only two votes arrive, so nothing passes and nothing conflicts.
assert show("silent", {1: "Bob", 2: "Bob"}, [], 3) == [False, False]
