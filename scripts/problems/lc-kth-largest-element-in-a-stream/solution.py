"""LeetCode 703: Kth Largest Element in a Stream. Every rung as its own class.

The code cards show KthLargest line for line. Scores are only ever added, never removed.
"""
import heapq
import math
from bisect import insort


# rung 1: keep every score, sort a copy on every add
class KthLargestSort:
    def __init__(self, k, nums):
        self.k = k
        self.scores = list(nums)

    def add(self, val):
        self.scores.append(val)
        ranked = sorted(self.scores, reverse=True)
        return ranked[self.k - 1]


# rung 2: keep only the k best, in sorted order
class KthLargestSortedK:
    def __init__(self, k, nums):
        self.k = k
        self.best = sorted(nums)[-k:]

    def add(self, val):
        insort(self.best, val)
        if len(self.best) > self.k:
            self.best.pop(0)
        return self.best[0]


# rung 3: keep only the k best, in a min heap (the code on the cards)
class KthLargest:
    def __init__(self, k, nums):
        self.k = k
        self.heap = []
        for num in nums:
            self.add(num)

    def add(self, val):
        heapq.heappush(self.heap, val)
        if len(self.heap) > self.k:
            heapq.heappop(self.heap)
        return self.heap[0]


# the common bug for the "Watch out" card (not a rung): it never fills a short heap
class KthLargestNoFill:
    def __init__(self, k, nums):
        self.heap = sorted(nums)[-k:]
        heapq.heapify(self.heap)

    def add(self, val):
        if val > self.heap[0]:
            heapq.heapreplace(self.heap, val)
        return self.heap[0]


# ---------- helpers for the tests and figures (not shown on a card) ----------
def run(cls, k, nums, adds):
    """The list of answers that add returns, one per value in adds."""
    tool = cls(k, nums)
    return [tool.add(v) for v in adds]


def trace(k, values):
    """Feed values one by one into KthLargest, starting empty.

    Returns one step per value: (value, heap after the push, dropped value or None, heap after).
    """
    tool = KthLargest(k, [])
    steps = []
    for v in values:
        pushed = list(tool.heap)
        heapq.heappush(pushed, v)
        out = pushed[0] if len(pushed) > k else None
        tool.add(v)
        steps.append((v, pushed, out, list(tool.heap)))
    return steps


def sort_steps(start, adds):
    """About n log2 n steps for each sort of the sort-on-every-add rung."""
    return sum(n * math.log2(n) for n in range(start + 1, start + adds + 1))
