"""What one holder of a given share of all stake could do, by the protocol's own thresholds."""
from fractions import Fraction

THIRD, HALF, TWO_THIRDS = Fraction(1, 3), Fraction(1, 2), Fraction(2, 3)


def can(share: Fraction) -> list[str]:
    out = []
    if share > THIRD:
        out.append("stall finality")          # the rest is under two thirds
        assert 1 - share < TWO_THIRDS
    if share > HALF:
        out.append("censor blocks")           # outweighs everyone else in the fork choice
    if share >= TWO_THIRDS:
        out.append("finalize alone")
    return out


assert can(Fraction(1, 4)) == []
assert can(Fraction(34, 100)) == ["stall finality"]
assert can(Fraction(51, 100)) == ["stall finality", "censor blocks"]
assert can(Fraction(2, 3)) == ["stall finality", "censor blocks", "finalize alone"]
SHOWN = (25, 34, 51, 67)                              # percent
for s in SHOWN:
    print(f"share {s}%: " + (", ".join(can(Fraction(s, 100))) or "none of these alone"))
