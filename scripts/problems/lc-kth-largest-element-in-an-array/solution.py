"""Kth Largest Element in an Array (LeetCode 215): every rung as its own function."""
import heapq
import random


def kth_largest_sort(nums, k):
    """The obvious way: sort from largest to smallest, read place k."""
    return sorted(nums, reverse=True)[k - 1]


def kth_largest_heap(nums, k):
    """Keep only the best k numbers in a min heap. Its top is the weakest keeper."""
    heap = []
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)
    return heap[0]


def kth_largest_select(nums, k):
    """Quickselect: split around a random number, then keep only the side that holds place k."""
    while True:
        pivot = random.choice(nums)
        big = [x for x in nums if x > pivot]
        small = [x for x in nums if x < pivot]
        same = len(nums) - len(big) - len(small)
        if k <= len(big):
            nums = big
        elif k <= len(big) + same:
            return pivot
        else:
            k -= len(big) + same
            nums = small


def kth_largest_keeps_k(nums, k):
    """The bug: k is not reduced after throwing away the bigger numbers."""
    while True:
        pivot = random.choice(nums)
        big = [x for x in nums if x > pivot]
        small = [x for x in nums if x < pivot]
        same = len(nums) - len(big) - len(small)
        if k <= len(big):
            nums = big
        elif k <= len(big) + same:
            return pivot
        else:
            nums = small


# ---------- traces that the walks draw ----------
def trace_heap(nums, k):
    """One event per number: (number, action, evicted number, heap after).

    action is 'push', 'replace' or 'skip'. Index 0 of the heap is its top.
    """
    heap, events = [], []
    for x in nums:
        action, out = "skip", None
        if len(heap) < k:
            heapq.heappush(heap, x)
            action = "push"
        elif x > heap[0]:
            out = heapq.heapreplace(heap, x)
            action = "replace"
        events.append((x, action, out, list(heap)))
    return events


def trace_select(nums, k, choose=random.choice):
    """One event per round: (numbers, k, pivot, bigger, equal count, smaller, side kept)."""
    rounds = []
    while True:
        pivot = choose(nums)
        bigger = [x for x in nums if x > pivot]
        smaller = [x for x in nums if x < pivot]
        equal = len(nums) - len(bigger) - len(smaller)
        if k <= len(bigger):
            side = "bigger"
        elif k <= len(bigger) + equal:
            side = "equal"
        else:
            side = "smaller"
        rounds.append((list(nums), k, pivot, bigger, equal, smaller, side))
        if side == "equal":
            return rounds
        if side == "bigger":
            nums = bigger
        else:
            k -= len(bigger) + equal
            nums = smaller


def first_pick(nums):
    """A bad way to choose: always the first number."""
    return nums[0]


# ---------- counting comparisons for the cost card ----------
class Counted:
    """A number that counts how often it is compared."""

    total = 0
    __slots__ = ("v",)

    def __init__(self, v):
        self.v = v

    def __lt__(self, other):
        Counted.total += 1
        return self.v < other.v

    def __gt__(self, other):
        Counted.total += 1
        return self.v > other.v


def comparisons(fn, values, k):
    """How many number comparisons fn makes on this input."""
    items = [Counted(v) for v in values]
    Counted.total = 0
    fn(items, k)
    return Counted.total
