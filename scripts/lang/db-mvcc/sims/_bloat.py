"""The long-report experiment, shared by bloat.py and the figures."""
import random

from _mvcc import setup

ROWS, PER_BLOCK, EVERY, BLOCKS = 1000, 50, 10, 100


def run(report):
    rng = random.Random(7)
    s = setup({i: 0 for i in range(ROWS)})
    snap = s.snapshot() if report else None
    history = [(0, s.slots, 0)]             # block, file slots, dead versions

    def block(number):
        xid = s.begin()
        for row in rng.sample(range(ROWS), PER_BLOCK):
            s.update(xid, row, s.latest(row, xid) + 1)
        s.commit(xid)
        if number % EVERY == 0:
            s.clean([snap] if snap is not None else [])
        history.append((number, s.slots, s.dead()))

    for n in range(1, BLOCKS + 1):
        block(n)
    if report:                              # the report still reads its old values
        assert sum(s.read(i, snap) for i in range(ROWS)) == 0
    return s, history, block
