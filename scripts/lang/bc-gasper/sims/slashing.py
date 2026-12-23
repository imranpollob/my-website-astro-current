"""The two Casper slashing rules: a port of is_slashable_attestation_data (phase0/beacon-chain.md).

A vote is (source epoch, target epoch, target block).
"""


def is_slashable(a, b):
    double = a != b and a[1] == b[1]
    surround = a[0] < b[0] and b[1] < a[1]
    return double or surround


def evidence(a, b):
    """The spec checks one order; whoever reports the pair picks it."""
    return is_slashable(a, b) or is_slashable(b, a)


DOUBLE = ((2, 3, "A"), (2, 3, "B"))
OUTER, INNER = (1, 4, "B"), (2, 3, "A")

assert evidence(*DOUBLE)
assert is_slashable(OUTER, INNER) and not is_slashable(INNER, OUTER)
assert OUTER[1] != INNER[1]  # not a double vote: only the surround rule sees it
assert not evidence((1, 2, "A"), (2, 3, "A"))  # one link after another: fine
assert not evidence((1, 2, "A"), (1, 3, "A"))  # same start: not a surround
assert not evidence((1, 3, "A"), (2, 4, "B"))  # crossing links: not a surround

# Two chains both get two thirds: V1 to V4 finalize checkpoint 2 with the link 2 -> 3,
# and V3 to V6 link 1 -> 4 on the other chain.
VALIDATORS = ["V1", "V2", "V3", "V4", "V5", "V6"]
SIDE_A = VALIDATORS[:4]
SIDE_B = VALIDATORS[2:]
assert len(SIDE_A) * 3 >= 2 * len(VALIDATORS) and len(SIDE_B) * 3 >= 2 * len(VALIDATORS)
BOTH = sorted(set(SIDE_A) & set(SIDE_B))
assert BOTH == ["V3", "V4"] and len(BOTH) * 3 == len(VALIDATORS)
assert all(evidence(INNER, OUTER) for _ in BOTH)

if __name__ == "__main__":
    print("double vote 2->3 A and 2->3 B:", evidence(*DOUBLE))
    print("1->4 surrounds 2->3:", evidence(OUTER, INNER), "| same target epoch:", OUTER[1] == INNER[1])
    print("signed both sides:", BOTH, "=", len(BOTH), "of", len(VALIDATORS))
