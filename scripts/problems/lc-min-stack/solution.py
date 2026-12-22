"""LeetCode 155, Min Stack. Every design on the short's ladder, as its own class.

push, pop, top and getMin. pop, top and getMin are only called on a non-empty stack.
The `reads` counters count the pile entries a search looks at, for the cost cards.
"""


class ScanStack:
    """The obvious way: a plain list, and get min searches all of it."""

    def __init__(self):
        self.items = []
        self.reads = 0

    def push(self, val):
        self.items.append(val)

    def pop(self):
        self.items.pop()

    def top(self):
        return self.items[-1]

    def getMin(self):
        self.reads += len(self.items)
        return min(self.items)


class OneSmallestStack:
    """Remember one smallest number. Popping it forces a new search."""

    def __init__(self):
        self.items = []
        self.smallest = None
        self.reads = 0

    def push(self, val):
        if not self.items or val < self.smallest:
            self.smallest = val
        self.items.append(val)

    def pop(self):
        val = self.items.pop()
        if val == self.smallest and self.items:
            self.reads += len(self.items)
            self.smallest = min(self.items)

    def top(self):
        return self.items[-1]

    def getMin(self):
        return self.smallest


class MinStack:
    """Every item carries the smallest value from itself down."""

    def __init__(self):
        self.stack = []

    def push(self, val):
        low = val
        if self.stack:
            low = min(val, self.stack[-1][1])
        self.stack.append((val, low))

    def pop(self):
        self.stack.pop()

    def top(self):
        return self.stack[-1][0]

    def getMin(self):
        return self.stack[-1][1]


class TwoPileStack:
    """A second pile that only takes a value no bigger than its own top."""

    def __init__(self):
        self.values = []
        self.mins = []

    def push(self, val):
        self.values.append(val)
        if not self.mins or val <= self.mins[-1]:
            self.mins.append(val)

    def pop(self):
        val = self.values.pop()
        if val == self.mins[-1]:
            self.mins.pop()

    def top(self):
        return self.values[-1]

    def getMin(self):
        return self.mins[-1]


class StrictTwoPileStack(TwoPileStack):
    """The common bug: < instead of <=, so a tie is never written down."""

    def push(self, val):
        self.values.append(val)
        if not self.mins or val < self.mins[-1]:
            self.mins.append(val)

    def getMin(self):
        return self.mins[-1] if self.mins else None


def run(cls, ops):
    """ops: a list like [("push", 5), ("getMin",), ("pop",)]. Returns what each call returns."""
    stack = cls()
    return [getattr(stack, name)(*args) for name, *args in ops]


def scan_worst_reads(calls=30_000):
    """Half the calls push, half ask for the minimum: each question reads the whole pile."""
    pushes = calls // 2
    return pushes * (calls - pushes)


def one_smallest_worst_reads(tall=10_000, calls=30_000):
    """A tall pile, then push a smaller number and pop it, again and again."""
    rounds = (calls - tall) // 2
    return tall * rounds
