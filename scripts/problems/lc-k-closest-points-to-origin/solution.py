"""K Closest Points to Origin (LeetCode 973): every rung as its own function."""
import heapq


def squared(point):
    """The squared distance to the origin. It orders points the same way as the distance."""
    x, y = point
    return x * x + y * y


def k_closest_sort(points, k):
    """The obvious way: sort every point by its squared distance, take the first k."""
    return sorted(points, key=squared)[:k]


def k_closest(points, k):
    """Keep only the best k points in a max heap (a min heap of negated distances)."""
    heap = []
    for x, y in points:
        d = x * x + y * y
        if len(heap) < k:
            heapq.heappush(heap, (-d, x, y))
        elif d < -heap[0][0]:
            heapq.heapreplace(heap, (-d, x, y))
    return [[x, y] for _, x, y in heap]


def k_closest_wrong_top(points, k):
    """The bug: the minus sign is forgotten, so the CLOSEST keeper sits on top."""
    heap = []
    for x, y in points:
        d = x * x + y * y
        if len(heap) < k:
            heapq.heappush(heap, (d, x, y))
        elif d < heap[0][0]:
            heapq.heapreplace(heap, (d, x, y))
    return [[x, y] for _, x, y in heap]


# ---------- traces that the walks draw ----------
def trace_heap(points, k, sign=-1):
    """One event per point, in order: (point, d, action, evicted point, heap after).

    action is 'push', 'replace' or 'skip'. The heap after is a list of points in array order,
    so index 0 is the top. sign=-1 is the right version, sign=1 the forgotten minus sign.
    """
    heap, events = [], []
    for x, y in points:
        d = x * x + y * y
        action, out = "skip", None
        if len(heap) < k:
            heapq.heappush(heap, (sign * d, x, y))
            action = "push"
        elif d < sign * heap[0][0]:
            old = heapq.heapreplace(heap, (sign * d, x, y))
            action, out = "replace", (old[1], old[2])
        events.append(((x, y), d, action, out, [(a, b) for _, a, b in heap]))
    return events
