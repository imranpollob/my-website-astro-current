"""A Sybil vote count: one name one vote, against votes weighted by a resource (computing power or locked coins).

The resource is in made-up units. Five honest nodes saw Bob's payment first. Mallory wants Carol's.
"""
HONEST = [f"N{i}" for i in range(1, 6)]
SHARE = 1000          # units of resource each honest node has, and Mallory has too
FAKES = 1000          # names Mallory makes


def mallory_names(names: int, resource: int) -> list[tuple[str, str, int]]:
    """Mallory's resource split evenly over many names, all voting for Carol."""
    assert resource % names == 0
    return [(f"M{i}", "Carol", resource // names) for i in range(names)]


def tally(votes, weighted: bool) -> dict[str, int]:
    out = {"Bob": 0, "Carol": 0}
    for _name, choice, resource in votes:
        out[choice] += resource if weighted else 1
    return out


def winner(t: dict[str, int]) -> str:
    assert t["Bob"] != t["Carol"]
    return max(t, key=t.get)


honest = [(n, "Bob", SHARE) for n in HONEST]
votes = honest + mallory_names(FAKES, SHARE)

by_name, by_weight = tally(votes, False), tally(votes, True)
assert by_name == {"Bob": 5, "Carol": 1000} and winner(by_name) == "Carol"
assert by_weight == {"Bob": 5000, "Carol": 1000} and winner(by_weight) == "Bob"
print(f"honest nodes {len(HONEST)} fake names {FAKES} share {SHARE}")
print(f"by name bob {by_name['Bob']} carol {by_name['Carol']} winner {winner(by_name)}")
print(f"by resource bob {by_weight['Bob']} carol {by_weight['Carol']} winner {winner(by_weight)}")

# Splitting the same resource over more names never changes its weight.
for names in (1, 10, 100, 1000):
    w = tally(honest + mallory_names(names, SHARE), True)["Carol"]
    assert w == SHARE
    print(f"split names {names} weight {w}")

# The limit of the defence: whoever holds most of the resource still wins.
big = tally(honest + mallory_names(FAKES, 6 * SHARE), True)
assert winner(big) == "Carol"
print(f"majority bob {big['Bob']} carol {big['Carol']} winner {winner(big)}")
