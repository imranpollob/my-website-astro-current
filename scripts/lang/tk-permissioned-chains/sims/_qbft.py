"""Toy QBFT: the quorum rules of the EEA QBFT specification, without real signatures or networking.
A round is: the proposer sends a block, every validator that got it sends a prepare, a validator that
sees a quorum of prepares sends a commit, and a quorum of commits adds the block."""

BANKS = ["A", "B", "C", "D", "E"]


def quorum(n):
    return (2 * n - 1) // 3 + 1          # EEA spec: quorum(setSize)


def faulty(n):
    return (n - 1) // 3                  # EEA spec: f(setSize)


def one_round(validators, online):
    """Returns (prepares, commits, added) for one round; offline validators send nothing."""
    up = [v for v in validators if v in online]
    prepares = len(up)
    commits = len(up) if prepares >= quorum(len(validators)) else 0
    return prepares, commits, commits >= quorum(len(validators))


def proposer(validators, turn):
    return validators[turn % len(validators)]    # they take turns
