"""Two cores, each adding to its own counter. A write needs that core to own the whole line."""
import sys
sys.dont_write_bytecode = True
from _toy import LINE, SLOT

WRITES = 1000             # by each core


def transfers(offset_b, writes=WRITES):
    """The two cores take turns writing. Count how often a line has to change owner."""
    owner, moves = dict(), 0
    for i in range(2 * writes):
        core = i % 2
        line = (0 if core == 0 else offset_b) // LINE
        if owner.get(line) != core:
            moves += 1
            owner[line] = core
    return moves


shared, apart = transfers(SLOT), transfers(LINE)
assert shared == 2000 and apart == 2
print(f"writes={2 * WRITES} same_line_moves={shared} separate_lines_moves={apart}")
