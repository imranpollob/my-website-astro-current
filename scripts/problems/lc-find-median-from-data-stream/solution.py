"""LeetCode 295, Find Median from Data Stream: every rung of the short.

Each rung is a class with addNum and findMedian, as LeetCode asks.
  MedianFinderSort    : keep a plain list, sort a copy on every find.
  MedianFinderInsort  : keep the list sorted, insert each number in place.
  MedianFinder        : two heaps; lo (max heap, signs flipped) keeps the extra number.
  MedianFinderCounts  : follow up, every number in 0..100; one counter per value.
  MedianFinderSizesOnly is the bug from the "Watch out" card, not a rung.
"""
from bisect import insort
from heapq import heappush, heappop


class MedianFinderSort:
    def __init__(self):
        self.nums = []

    def addNum(self, num):
        self.nums.append(num)

    def findMedian(self):
        s = sorted(self.nums)
        n = len(s)
        if n % 2:
            return s[n // 2]
        return (s[n // 2 - 1] + s[n // 2]) / 2


class MedianFinderInsort:
    def __init__(self):
        self.nums = []

    def addNum(self, num):
        insort(self.nums, num)

    def findMedian(self):
        s, n = self.nums, len(self.nums)
        if n % 2:
            return s[n // 2]
        return (s[n // 2 - 1] + s[n // 2]) / 2


class MedianFinder:
    def __init__(self):
        self.lo, self.hi = [], []

    def addNum(self, num):
        if not self.lo or num <= -self.lo[0]:
            heappush(self.lo, -num)
        else:
            heappush(self.hi, num)
        if len(self.hi) > len(self.lo):
            heappush(self.lo, -heappop(self.hi))
        elif len(self.lo) > len(self.hi) + 1:
            heappush(self.hi, -heappop(self.lo))

    def findMedian(self):
        if len(self.lo) > len(self.hi):
            return -self.lo[0]
        return (-self.lo[0] + self.hi[0]) / 2


class MedianFinderCounts:
    """Follow up: every number is in 0..100."""

    def __init__(self):
        self.count = [0] * 101
        self.n = 0

    def addNum(self, num):
        self.count[num] += 1
        self.n += 1

    def findMedian(self):
        """One walk over the counters, adding up the counts, picks up both middle positions."""
        n = self.n
        a, b = (n + 1) // 2, n // 2 + 1     # equal when n is odd
        seen, first = 0, None
        for v in range(101):
            seen += self.count[v]
            if first is None and seen >= a:
                first = v
            if seen >= b:
                return first if a == b else (first + v) / 2


class MedianFinderSizesOnly:
    """The bug: balance the sizes, but never compare. Wrong answers."""

    def __init__(self):
        self.lo, self.hi = [], []

    def addNum(self, num):
        if len(self.lo) == len(self.hi):
            heappush(self.lo, -num)
        else:
            heappush(self.hi, num)

    def findMedian(self):
        if len(self.lo) > len(self.hi):
            return -self.lo[0]
        return (-self.lo[0] + self.hi[0]) / 2


def run(cls, ops):
    """Replay LeetCode-style operations: ("add", num) or ("find",). Returns the find answers."""
    m, out = cls(), []
    for op in ops:
        if op[0] == "add":
            m.addNum(op[1])
        else:
            out.append(m.findMedian())
    return out


# ---------- traces for the figures (tested in test_solution.py) ----------

def heap_trace(ops):
    """Replay MedianFinder step by step.
    Per add: ("add", num, side, moved, lo sorted, hi sorted); side is "L" or "R",
    moved is None, ("L>R", value) or ("R>L", value).
    Per find: ("find", answer, lo sorted, hi sorted)."""
    m, out = MedianFinder(), []
    for op in ops:
        if op[0] == "add":
            num = op[1]
            side = "L" if (not m.lo or num <= -m.lo[0]) else "R"
            lo_before, hi_before = len(m.lo), len(m.hi)
            m.addNum(num)
            moved = None
            if side == "L" and len(m.lo) == lo_before:
                moved = ("L>R", _moved_value(m, "L>R"))
            elif side == "R" and len(m.hi) == hi_before:
                moved = ("R>L", _moved_value(m, "R>L"))
            out.append(("add", num, side, moved, sorted(-v for v in m.lo), sorted(m.hi)))
        else:
            out.append(("find", m.findMedian(), sorted(-v for v in m.lo), sorted(m.hi)))
    return out


def _moved_value(m, how):
    # The moved number is the new top of the side it moved to.
    return m.hi[0] if how == "L>R" else -m.lo[0]


def sizes_only_trace(nums):
    """The bug: (num, side) per add, then the final lo and hi, sorted."""
    m, sides = MedianFinderSizesOnly(), []
    for num in nums:
        sides.append("L" if len(m.lo) == len(m.hi) else "R")
        m.addNum(num)
    return sides, sorted(-v for v in m.lo), sorted(m.hi)


def counts_walk(nums):
    """The follow-up find walk: (value, count, running total) for each counter visited
    until the running total reaches the middle position k (odd count)."""
    m = MedianFinderCounts()
    for v in nums:
        m.addNum(v)
    k = m.n // 2 + 1
    steps, seen = [], 0
    for v in range(101):
        seen += m.count[v]
        if m.count[v]:
            steps.append((v, m.count[v], seen))
        if seen >= k:
            return k, steps, v


def sort_steps(adds_and_finds):
    """Rough step count for MedianFinderSort when calls alternate add, find:
    the find after k adds sorts k numbers, about k log2 k comparisons."""
    import math
    total = 0
    for k in range(1, adds_and_finds // 2 + 1):
        total += k * math.log2(k) if k > 1 else 1
    return total
