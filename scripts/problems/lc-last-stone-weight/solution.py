"""LeetCode 1046: Last Stone Weight. Every rung as its own function.

The code card shows last_stone_weight line for line. Both rungs leave the input list alone.
"""
import heapq
import random


# rung 1: sort the whole pile on every turn, then smash the two at the end
def last_stone_weight_sort(stones):
    pile = list(stones)
    while len(pile) > 1:
        pile.sort()
        y = pile.pop()
        x = pile.pop()
        if y != x:
            pile.append(y - x)
    return pile[0] if pile else 0


# rung 2: a max heap, made from Python's min heap by flipping every sign (the code on the cards)
def last_stone_weight(stones):
    heap = [-stone for stone in stones]
    heapq.heapify(heap)
    while len(heap) > 1:
        y = -heapq.heappop(heap)
        x = -heapq.heappop(heap)
        if y != x:
            heapq.heappush(heap, -(y - x))
    return -heap[0] if heap else 0


# the common bug for the "Watch out" card (not a rung): it reads the top of a heap that may be empty
def last_stone_weight_no_check(stones):
    heap = [-stone for stone in stones]
    heapq.heapify(heap)
    while len(heap) > 1:
        y = -heapq.heappop(heap)
        x = -heapq.heappop(heap)
        if y != x:
            heapq.heappush(heap, -(y - x))
    return -heap[0]


# ---------- traces for the walk animations and the cost card (not shown on a card) ----------
def sort_turns(stones):
    """One entry per turn of the sorting rung: (sorted pile, heavier, lighter, leftover, pile after the smash)."""
    pile, turns = list(stones), []
    while len(pile) > 1:
        pile.sort()
        line = list(pile)
        y = pile.pop()
        x = pile.pop()
        if y != x:
            pile.append(y - x)
        turns.append((line, y, x, y - x, list(pile)))
    return turns


def heap_turns(stones):
    """The heap rung step by step, with weights shown positive.

    Returns (first heap, turns). Each turn is (y, heap after the first pop, x, heap after the second pop,
    leftover, heap after the push, or None when the two stones tie).
    """
    heap = [-stone for stone in stones]
    heapq.heapify(heap)
    shown = lambda: [-v for v in heap]
    first, turns = shown(), []
    while len(heap) > 1:
        y = -heapq.heappop(heap)
        after_y = shown()
        x = -heapq.heappop(heap)
        after_x = shown()
        pushed = None
        if y != x:
            heapq.heappush(heap, -(y - x))
            pushed = shown()
        turns.append((y, after_y, x, after_x, y - x, pushed))
    return first, turns


class Counted:
    """A weight that counts every comparison made on it."""

    total = 0

    def __init__(self, v):
        self.v = v

    def __lt__(self, other):
        Counted.total += 1
        return self.v < other.v


def comparisons_sort(stones):
    pile = [Counted(s) for s in stones]
    Counted.total = 0
    while len(pile) > 1:
        pile.sort()
        y = pile.pop()
        x = pile.pop()
        if y.v != x.v:
            pile.append(Counted(y.v - x.v))
    return Counted.total


def comparisons_heap(stones):
    heap = [Counted(-s) for s in stones]
    Counted.total = 0
    heapq.heapify(heap)
    while len(heap) > 1:
        y = heapq.heappop(heap)
        x = heapq.heappop(heap)
        if y.v != x.v:
            heapq.heappush(heap, Counted(y.v - x.v))
    return Counted.total


def sample_pile(n, seed=7):
    """A random pile inside LeetCode's weight limit (1 to 1000), the same every time, for the cost card."""
    rng = random.Random(seed)
    return [rng.randint(1, 1000) for _ in range(n)]
