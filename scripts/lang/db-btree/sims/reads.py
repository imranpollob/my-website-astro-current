"""How many pages one lookup reads: scan, two-way tree, wide tree. A toy model."""
import random

N = 1_000_000_000      # transfers
FAN = 300              # keys per index page, toy (the System Design short used the same)
ROWS = 40              # table rows per page, toy
BUSY = 10_000          # transfers of one busy address, toy


def levels(n, fan):
    """Smallest number of levels whose reach, fan ** levels, covers n keys."""
    h, reach = 0, 1
    while reach < n:
        h, reach = h + 1, reach * fan
    return h


FULL, HALF, TWO = levels(N, FAN), levels(N, FAN // 2), levels(N, 2)
SCAN = N // ROWS
TREE = FULL + 1        # index pages, then the row's table page
REACH = [FAN ** h for h in range(1, FULL + 1)]


def busy():
    """Pages for every transfer of one busy address: walk, leaf chain, table pages."""
    rng = random.Random(7)
    table = {r // ROWS for r in rng.sample(range(N), BUSY)}
    leaves = -(-BUSY // FAN)
    return FULL, leaves - 1, len(table)


if __name__ == "__main__":
    assert (FULL, HALF, TWO) == (4, 5, 30)
    assert REACH == [300, 90_000, 27_000_000, 8_100_000_000]
    assert SCAN == 25_000_000 and TREE == 5
    assert levels(8 * N, FAN) == FULL          # eight times the rows, same depth
    walk, more, table = busy()
    assert walk == 4 and more == 33 and 9_900 < table <= BUSY
    print("levels for a billion keys: full", FULL, "half full", HALF, "two-way", TWO)
    print("reach by level:", REACH)
    print("scan:", SCAN, "table pages; tree:", FULL, "index pages + 1 table page =", TREE)
    print("eight billion keys:", levels(8 * N, FAN), "levels")
    print("busy address:", walk, "pages down,", more, "more leaves,", table, "table pages")
