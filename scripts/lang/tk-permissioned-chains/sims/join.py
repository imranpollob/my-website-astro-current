"""A sixth bank joins: each validator puts its yes vote in a block it proposes, and more than half
of the existing validators must have voted."""
from _qbft import BANKS, faulty, one_round, proposer, quorum

validators = list(BANKS)
votes, turn = set(), 0
while "F" not in validators:
    who = proposer(validators, turn)
    votes.add(who)
    turn += 1
    passed = len(votes) > len(BANKS) / 2
    print(f"block {turn} proposer {who} votes {len(votes)} of {len(BANKS)} {'joins' if passed else 'waits'}")
    if passed:
        validators.append("F")
    else:
        assert len(votes) <= 2

assert len(votes) == 3 and turn == 3
n = len(validators)
print(f"validators {n} quorum {quorum(n)} faulty {faulty(n)}")
assert n == 6 and quorum(n) == 4 and faulty(n) == 1
assert one_round(validators, set("ABCD"))[2] and not one_round(validators, set("ABC"))[2]
