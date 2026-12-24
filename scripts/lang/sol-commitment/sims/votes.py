"""Toy stake and the two ways Alpenglow finalizes a block (SIMD-0326):
one round of votes from 80% of stake, or two rounds from 60% each."""
STAKE = {"V1": 30, "V2": 25, "V3": 20, "V4": 15, "V5": 10}   # made up, adds to 100
FAST, SLOW = 80, 60


def stake(voters):
    return sum(STAKE[v] for v in voters)


def finalized(first_round, second_round=()):
    return stake(first_round) >= FAST or (stake(first_round) >= SLOW and stake(second_round) >= SLOW)


assert sum(STAKE.values()) == 100
ONE = ["V1", "V2", "V3", "V4"]          # V5 is slow
assert stake(ONE) == 90 and finalized(ONE)
assert not finalized(["V1", "V2"])      # 55: not even 60
assert not finalized(["V1", "V3", "V4"])               # 65, one round only
assert finalized(["V1", "V3", "V4"], ["V1", "V3", "V4"])
print("one round:", " ".join(ONE), "=", stake(ONE), "percent, finalized")
