"""Alice's balance at one named block, asked of one node or of three.

Toy model: N1, N2 and N3 lag as in _lag.py, and a node without the named block returns an
error, so it casts no vote. N3 also has a bug: a share BUG of its answers is a wrong number. All
cases are enumerated.
"""
from fractions import Fraction
from itertools import product

from _lag import BUG, DEPTH, LAG, chance, per100

TRUE, FALSE = 5, 8

one = {"right": Fraction(0), "wrong": Fraction(0), "none": Fraction(0)}
three = {"right": Fraction(0), "wrong": Fraction(0), "none": Fraction(0)}
for lags in product(LAG, repeat=3):
    for bugged, pb in ((True, BUG), (False, 1 - BUG)):
        p = chance(lags) * pb
        answers = []
        for i, x in enumerate(lags):
            if x > DEPTH:
                answers.append(None)       # block not found
            else:
                answers.append(FALSE if i == 2 and bugged else TRUE)
        for a in answers:                  # trust one node, picked evenly
            key = "none" if a is None else "right" if a == TRUE else "wrong"
            one[key] += p / 3
        agreed = [v for v in (TRUE, FALSE) if answers.count(v) >= 2]
        three["right" if agreed == [TRUE] else "wrong" if agreed else "none"] += p

assert sum(one.values()) == 1 and sum(three.values()) == 1
assert three["wrong"] == 0                 # one bad node cannot reach two votes
assert one["wrong"] > 0 and three["none"] < one["none"] and three["right"] > one["right"]


for name, t in (("one node", one), ("two of three", three)):
    print(f"{name}: right {per100(t['right'])} wrong {per100(t['wrong'])} no answer {per100(t['none'])}")
print(f"bug: {BUG.numerator} answer in {BUG.denominator} from N3 is wrong")
