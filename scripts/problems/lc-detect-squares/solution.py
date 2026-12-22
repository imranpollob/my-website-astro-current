"""Detect Squares (LeetCode 2013): every rung of the short, plus the traces its figures replay."""
from collections import Counter
from itertools import combinations


def is_square(*corners):
    """True when four points are the corners of a flat square with a side longer than zero."""
    xs = sorted({x for x, _ in corners})
    ys = sorted({y for _, y in corners})
    return (len(set(corners)) == 4 and len(xs) == 2 and len(ys) == 2
            and xs[1] - xs[0] == ys[1] - ys[0])


class TripleSquares:
    """Rung 1: keep a list, and try every three stored points."""

    def __init__(self):
        self.points = []

    def add(self, point):
        self.points.append(tuple(point))

    def count(self, point):
        query = tuple(point)
        return sum(is_square(query, a, b, c) for a, b, c in combinations(self.points, 3))


class ListSquares:
    """Rung 2: each stored point as the far corner, copies counted by reading the list."""

    def __init__(self):
        self.points = []

    def add(self, point):
        self.points.append(tuple(point))

    def count(self, point):
        qx, qy = point
        total = 0
        for x, y in self.points:
            side = x - qx
            if side and abs(y - qy) == abs(side):
                total += self.points.count((qx, y)) * self.points.count((x, qy))
        return total


class DetectSquares:
    """Rung 3: the same far corners, with a tally of copies for every point."""

    def __init__(self):
        self.at = Counter()

    def add(self, point):
        self.at[tuple(point)] += 1

    def count(self, point):
        qx, qy = point
        at, total = self.at, 0
        for (x, y), n in at.items():
            side = x - qx
            if side and abs(y - qy) == abs(side):
                total += n * at[qx, y] * at[x, qy]
        return total


class NoSizeCheck(DetectSquares):
    """The bug on the "Watch out" card: the side may be zero."""

    def count(self, point):
        qx, qy = point
        at, total = self.at, 0
        for (x, y), n in at.items():
            side = x - qx
            if abs(y - qy) == abs(side):
                total += n * at[qx, y] * at[x, qy]
        return total


def run(cls, ops):
    """ops: ("add", point) or ("count", point). Returns the answers of the counts."""
    store = cls()
    answers = []
    for op, point in ops:
        if op == "add":
            store.add(point)
        else:
            answers.append(store.count(point))
    return answers


def trace_triples(points, query):
    """Rung 1 as it runs: (try number, the three indices, is it a square, total so far)."""
    total, out = 0, []
    for k, trio in enumerate(combinations(range(len(points)), 3), 1):
        hit = is_square(query, *(points[i] for i in trio))
        total += hit
        out.append((k, trio, hit, total))
    return out


def trace_far(points, query):
    """Rung 2 as it runs: (point, kind, column copies, row copies, gained, total so far).

    kind is "level" (same row or column as the query), "rect" (not as far across as up)
    or "corner" (a far corner, which may still gain nothing).
    """
    qx, qy = query
    total, out = 0, []
    for x, y in points:
        side = x - qx
        if not side or y == qy:
            out.append(((x, y), "level", 0, 0, 0, total))
        elif abs(y - qy) != abs(side):
            out.append(((x, y), "rect", 0, 0, 0, total))
        else:
            up, across = points.count((qx, y)), points.count((x, qy))
            total += up * across
            out.append(((x, y), "corner", up, across, up * across, total))
    return out


def worst_total(per_count, calls=3000):
    """The most work over `calls` calls, over every split into a adds and calls - a counts."""
    return max((per_count(a) * (calls - a), a) for a in range(calls + 1))
