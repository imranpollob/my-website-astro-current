"""Availability of a chain of hard, independent dependencies, and of redundant copies."""
from fractions import Fraction as F

import _facts

A = F(999, 1000)
MONTH_MIN = _facts.DAYS * 24 * 60


def chain(n, a=A):
    return a ** n


def two_copies(a=A):
    return 1 - (1 - a) * (1 - a)


for n in range(1, 11):
    print(f"chain {n} percent {float(chain(n)) * 100:.3f} down {float((1 - chain(n)) * MONTH_MIN):.1f}")
assert f"{float(chain(5)) * 100:.1f}" == "99.5"
assert 4.9 < (1 - chain(5)) / (1 - A) < 5                  # "about five times the downtime"
assert f"{float(chain(3, F(9999, 10000))) * 100:.2f}" == _facts.AWS_THREE_AT_FOUR_NINES

pair = two_copies()
assert f"{float(pair) * 100:.4f}" == _facts.AWS_TWO_AT_THREE_NINES       # on paper: six nines
print(f"pair independent {float(pair) * 100:.4f}")
# both copies also need one shared database at three nines
shared = pair * A
assert shared < A                                           # back below three nines
print(f"pair shared {float(shared) * 100:.4f}")
