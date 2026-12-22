"""Minimum Interval to Include Each Query (LeetCode 1851): every rung as its own function.

An interval [start, end] includes both of its ends, so its size is end - start + 1.
For each query, return the size of the smallest interval that contains it, or -1
when no interval does. Answers come back in the order the queries were given.
"""
import heapq


def min_interval_brute(intervals, queries):
    """The obvious way: for every query, check every interval."""
    result = []
    for q in queries:
        best = -1
        for start, end in intervals:
            if start <= q <= end:
                size = end - start + 1
                if best == -1 or size < best:
                    best = size
        result.append(best)
    return result


def min_interval_open_list(intervals, queries):
    """Sort both, sweep left to right, and keep a plain list of the open intervals."""
    todo = sorted(intervals, reverse=True)
    open_now, answer = [], {}
    for q in sorted(queries):
        while todo and todo[-1][0] <= q:
            open_now.append(todo.pop())
        open_now = [iv for iv in open_now if iv[1] >= q]
        answer[q] = min((e - s + 1 for s, e in open_now), default=-1)
    return [answer[q] for q in queries]


def min_interval(intervals, queries):
    """The same sweep, with the open intervals in a min heap ordered by size."""
    todo = sorted(intervals, reverse=True)
    heap, answer = [], {}
    for q in sorted(queries):
        while todo and todo[-1][0] <= q:
            start, end = todo.pop()
            size = end - start + 1
            heapq.heappush(heap, (size, end))
        while heap and heap[0][1] < q:
            heapq.heappop(heap)
        answer[q] = heap[0][0] if heap else -1
    return [answer[q] for q in queries]


def min_interval_smallest_first(intervals, queries):
    """Another way: the smallest interval answers every open query inside it (union find)."""
    points = sorted(set(queries))
    nxt = list(range(len(points) + 1))      # nxt[i] leads to the first open query at or after i

    def find(i):
        while nxt[i] != i:
            nxt[i] = nxt[nxt[i]]
            i = nxt[i]
        return i

    answer = {}
    for start, end in sorted(intervals, key=lambda iv: iv[1] - iv[0]):
        lo, hi = 0, len(points)             # first query at or after start
        while lo < hi:
            mid = (lo + hi) // 2
            if points[mid] < start:
                lo = mid + 1
            else:
                hi = mid
        i = find(lo)
        while i < len(points) and points[i] <= end:
            answer[points[i]] = end - start + 1
            nxt[i] = i + 1
            i = find(i)
    return [answer.get(q, -1) for q in queries]


def min_interval_buggy_if(intervals, queries):
    """Not a rung: pops at most one ended interval per query (if instead of while)."""
    todo = sorted(intervals, reverse=True)
    heap, answer = [], {}
    for q in sorted(queries):
        while todo and todo[-1][0] <= q:
            start, end = todo.pop()
            heapq.heappush(heap, (end - start + 1, end))
        if heap and heap[0][1] < q:
            heapq.heappop(heap)
        answer[q] = heap[0][0] if heap else -1
    return [answer[q] for q in queries]


def brute_trace(intervals, queries):
    """(query, [state of each interval], answer); a state is 'in', 'early' (not started) or 'ended'."""
    out = []
    for q, best in zip(queries, min_interval_brute(intervals, queries)):
        states = ["early" if q < s else "ended" if q > e else "in" for s, e in intervals]
        out.append((q, states, best))
    return out


def open_list_trace(intervals, queries):
    """(query, opened, looked_at, dropped, open_after, answer) for each query of the sweep."""
    todo, open_now, out = sorted(intervals, reverse=True), [], []
    for q in sorted(queries):
        opened = []
        while todo and todo[-1][0] <= q:
            opened.append(tuple(todo.pop()))
        looked = open_now + opened
        dropped = [iv for iv in looked if iv[1] < q]
        open_now = [iv for iv in looked if iv[1] >= q]
        out.append((q, opened, looked, dropped, list(open_now), min((e - s + 1 for s, e in open_now), default=-1)))
    return out


def heap_trace(intervals, queries):
    """(query, pushed, popped, heap_after, answer); heap_after is in size order, smallest first."""
    todo, heap, out = sorted(intervals, reverse=True), [], []
    for q in sorted(queries):
        pushed, popped = [], []
        while todo and todo[-1][0] <= q:
            start, end = todo.pop()
            heapq.heappush(heap, (end - start + 1, end))
            pushed.append((end - start + 1, end))
        while heap and heap[0][1] < q:
            popped.append(heapq.heappop(heap))
        out.append((q, pushed, popped, sorted(heap), heap[0][0] if heap else -1))
    return out


def smallest_first_trace(intervals, queries):
    """((start, end), size, queries it answers) for each interval, smallest first."""
    left, out = set(queries), []
    for start, end in sorted(intervals, key=lambda iv: iv[1] - iv[0]):
        took = sorted(q for q in left if start <= q <= end)
        left -= set(took)
        out.append(((start, end), end - start + 1, took))
    return out
