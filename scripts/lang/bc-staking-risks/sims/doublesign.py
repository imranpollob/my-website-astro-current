"""Two machines with one key. The slashable rule is a port of is_slashable_attestation_data (phase0).
No real signatures: a vote is (validator, source epoch, target epoch, head block)."""
from typing import NamedTuple


class Vote(NamedTuple):
    validator: str
    source: int
    target: int
    head: str


def slashable(a: Vote, b: Vote) -> bool:
    double = a != b and a.target == b.target
    surround = a.source < b.source and b.target < a.target
    return double or surround


class Machine:
    """A validator client with its own slashing protection database."""

    def __init__(self, database=None):
        self.database = [] if database is None else database

    def sign(self, vote: Vote):
        if any(slashable(old, vote) or slashable(vote, old) for old in self.database):
            return None
        self.database.append(vote)
        return vote


# Machine B hears of the newest block late, so it sees a different head.
EPOCH, NEW_HEAD, OLD_HEAD = 10, "Y", "X"
seen_by_a = Vote("V1", EPOCH - 1, EPOCH, NEW_HEAD)
seen_by_b = Vote("V1", EPOCH - 1, EPOCH, OLD_HEAD)

one = Machine()
assert one.sign(seen_by_a) and one.sign(seen_by_b) is None      # one diary stops the second vote
left, right = Machine(), Machine()
a, b = left.sign(seen_by_a), right.sign(seen_by_b)
assert a and b and slashable(a, b)                              # two diaries: both sign, and it is slashable
assert not slashable(a, a)                                      # the same vote twice is not an offence
assert not slashable(a, Vote("V1", EPOCH, EPOCH + 1, "Z"))          # the next epoch is fine

print("one machine: second vote refused")
print("two machines: both votes signed, slashable yes")
print(f"same target epoch {a.target}, heads {a.head!r} and {b.head!r}")

# The SSV post-mortem of 10 September 2025: one validator, then a cluster of 39.
CLUSTER = 39
print(f"ssv cluster validators {CLUSTER}")
