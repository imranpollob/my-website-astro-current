import random

import pytest

from solution import (MinStack, OneSmallestStack, ScanStack, StrictTwoPileStack, TwoPileStack,
                      one_smallest_worst_reads, run, scan_worst_reads)

RUNGS = [ScanStack, OneSmallestStack, MinStack, TwoPileStack]
LO, HI = -2**31, 2**31 - 1


class Brute:
    """Independent reference: keep every value, and find the smallest by sorting a copy."""

    def __init__(self):
        self.seen = []

    def push(self, val):
        self.seen = self.seen + [val]

    def pop(self):
        self.seen = self.seen[:-1]

    def top(self):
        return self.seen[len(self.seen) - 1]

    def getMin(self):
        return sorted(self.seen)[0]


def ops_of(*steps):
    return [s if isinstance(s, tuple) else (s,) for s in steps]


# ---------- the official example ----------
OFFICIAL = ops_of(("push", -2), ("push", 0), ("push", -3), "getMin", "pop", "top", "getMin")
OFFICIAL_OUT = [None, None, None, -3, None, 0, -2]


@pytest.mark.parametrize("cls", RUNGS + [Brute])
def test_official(cls):
    assert run(cls, OFFICIAL) == OFFICIAL_OUT


# ---------- the traces the cards show ----------
def answers(cls, ops):
    return [r for r in run(cls, ops) if r is not None]


@pytest.mark.parametrize("cls", RUNGS)
def test_cover_and_problem_cards(cls):
    cover = ops_of(("push", 5), ("push", 8), ("push", 3), "getMin", "pop", "getMin")
    assert answers(cls, cover) == [3, 5]
    first = ops_of(("push", 5), ("push", 8), ("push", 3), "top", "pop", "top")
    assert answers(cls, first) == [3, 8]
    second = ops_of(("push", 5), ("push", 8), ("push", 2), ("push", 9), "getMin", "top", "pop", "pop", "getMin")
    assert answers(cls, second) == [2, 9, 5]


@pytest.mark.parametrize("cls", RUNGS)
def test_walk(cls):
    walk = ops_of(("push", 5), ("push", 8), ("push", 3), ("push", 6),
                  "getMin", "pop", "getMin", "pop", "getMin", "top")
    assert answers(cls, walk) == [3, 3, 5, 8]


def test_walk_notes():
    s = MinStack()
    for v in (5, 8, 3, 6):
        s.push(v)
    assert s.stack == [(5, 5), (8, 5), (3, 3), (6, 3)]


def test_one_smallest_walk():
    s = OneSmallestStack()
    seen = []
    for v in (5, 8, 3, 6):
        s.push(v)
        seen.append(s.getMin())
    assert seen == [5, 5, 3, 3]
    s.pop()
    assert (s.getMin(), s.reads) == (3, 0)          # popping the 6 costs no search
    s.pop()
    assert (s.getMin(), s.reads) == (5, 2)          # popping the 3 searches 5 and 8


def test_two_pile_walk():
    s = TwoPileStack()
    for v in (5, 8, 3, 6):
        s.push(v)
    assert (s.values, s.mins) == ([5, 8, 3, 6], [5, 3])
    s.pop()
    assert (s.values, s.mins) == ([5, 8, 3], [5, 3])
    s.pop()
    assert (s.values, s.mins) == ([5, 8], [5])


def test_tie_needs_its_own_note():
    good, bad = TwoPileStack(), StrictTwoPileStack()
    for s in (good, bad):
        for v in (5, 3, 3):
            s.push(v)
    assert good.mins == [5, 3, 3] and bad.mins == [5, 3]
    good.pop()
    bad.pop()
    assert good.getMin() == 3
    assert bad.getMin() == 5 and bad.values == [5, 3]      # wrong: a 3 is still there


# ---------- edge cases from "The rules" ----------
@pytest.mark.parametrize("cls", RUNGS)
def test_limits_and_negatives(cls):
    ops = ops_of(("push", HI), "getMin", ("push", LO), "getMin", "top", "pop", "getMin", "top", "pop",
                 ("push", 0), "getMin", ("push", -1), "getMin")
    assert answers(cls, ops) == [HI, LO, LO, HI, HI, 0, -1]


@pytest.mark.parametrize("cls", RUNGS)
def test_empty_then_reuse(cls):
    ops = ops_of(("push", 1), "pop", ("push", 9), "getMin", "top")
    assert answers(cls, ops) == [9, 9]


# ---------- random sequences against the reference ----------
def random_ops(rng):
    pool = rng.choice([range(-3, 4), range(-100, 101), [LO, HI, -1, 0, 1]])
    ops, size = [], 0
    for _ in range(rng.randint(1, 60)):
        name = rng.choice(["push", "push", "pop", "top", "getMin"]) if size else "push"
        if name == "push":
            ops.append(("push", rng.choice(pool)))
            size += 1
        else:
            ops.append((name,))
            size -= name == "pop"
    return ops


def test_random_against_brute():
    rng = random.Random(155)
    for _ in range(3000):
        ops = random_ops(rng)
        want = run(Brute, ops)
        for cls in RUNGS:
            assert run(cls, ops) == want, (cls.__name__, ops)


# ---------- the costs on the cards, counted ----------
def test_scan_worst_case_reads():
    s = ScanStack()
    for v in range(15_000):
        s.push(v)
    for _ in range(15_000):
        s.getMin()
    assert s.reads == scan_worst_reads() == 225_000_000


def test_one_smallest_worst_case_reads():
    s = OneSmallestStack()
    for _ in range(10_000):
        s.push(7)
    for _ in range(10_000):
        s.push(1)
        s.pop()
    assert s.reads == one_smallest_worst_reads() == 100_000_000
    assert 10_000 + 2 * 10_000 == 30_000                # within the call limit
