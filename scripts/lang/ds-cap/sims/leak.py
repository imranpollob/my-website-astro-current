"""The inactivity leak seen from each side of a very long cut, as arithmetic on stake."""
from fractions import Fraction

from _chains import SHARE_A, SHARE_B, TWO_THIRDS, stake_left_needed

for name, here, away in (("A", SHARE_A, SHARE_B), ("B", SHARE_B, SHARE_A)):
    left = stake_left_needed(here)
    assert 0 < left < away                                   # the absent stake has to drain
    assert Fraction(here) / (here + left) == TWO_THIRDS      # then this side is two thirds again
    print(f"side {name}: hears {here}, the other {away} must drain to {left} before it is two thirds")
# Both sides can get there, so both can finalize, with histories that differ since the cut.
