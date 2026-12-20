from heapq import heappush, heappop


def merge_k(lists):
    heap = []
    for i, lst in enumerate(lists):
        if lst:
            heappush(heap, (lst[0], i, 0))
    merged = []
    while heap:
        val, i, j = heappop(heap)
        merged.append(val)
        if j + 1 < len(lists[i]):
            nxt = lists[i][j + 1]
            heappush(heap, (nxt, i, j + 1))
    return merged


def smallest_range(lists):
    heap = []
    for i, lst in enumerate(lists):
        heappush(heap, (lst[0], i, 0))
    hi = max(lst[0] for lst in lists)
    best = (heap[0][0], hi)
    # heap holds the fronts, hi the max
    while True:
        lo, i, j = heappop(heap)
        if hi - lo < best[1] - best[0]:
            best = (lo, hi)
        if j + 1 == len(lists[i]):
            return best
        nxt = lists[i][j + 1]
        hi = max(hi, nxt)
        heappush(heap, (nxt, i, j + 1))


def kth_smallest(lists, k):
    heap = []
    for i, lst in enumerate(lists):
        if lst:
            heappush(heap, (lst[0], i, 0))
    for _ in range(k):
        val, i, j = heappop(heap)
        if j + 1 < len(lists[i]):
            heappush(heap, (lists[i][j + 1], i, j + 1))
    return val


# ---------- traces for the figures (same steps as the functions above) ----------

def scan_merge(lists):
    """The obvious way: compare every front for each number. Returns (merged, comparisons)."""
    pos = [0] * len(lists)
    merged, comps = [], 0
    while True:
        best = None
        for i, lst in enumerate(lists):
            if pos[i] < len(lst):
                comps += 1
                if best is None or lst[pos[i]] < lists[best][pos[best]]:
                    best = i
        if best is None:
            return merged, comps
        merged.append(lists[best][pos[best]])
        pos[best] += 1


def push_trace(lists):
    """Heap list after each push while loading the fronts."""
    heap, states = [], []
    for i, lst in enumerate(lists):
        if lst:
            heappush(heap, (lst[0], i, 0))
            states.append(list(heap))
    return states


def merge_trace(lists):
    """One step per pop: (popped, list index, pushed or None, heap after pop, heap after push)."""
    heap = []
    for i, lst in enumerate(lists):
        if lst:
            heappush(heap, (lst[0], i, 0))
    steps = []
    while heap:
        val, i, j = heappop(heap)
        after_pop = list(heap)
        pushed = None
        if j + 1 < len(lists[i]):
            pushed = lists[i][j + 1]
            heappush(heap, (pushed, i, j + 1))
        steps.append((val, i, pushed, after_pop, list(heap)))
    return steps


def range_trace(lists):
    """One step per pop: (lo, hi, list index, pushed or None, best after this step)."""
    heap = []
    for i, lst in enumerate(lists):
        heappush(heap, (lst[0], i, 0))
    hi = max(lst[0] for lst in lists)
    best = (heap[0][0], hi)
    steps = []
    while True:
        lo, i, j = heappop(heap)
        if hi - lo < best[1] - best[0]:
            best = (lo, hi)
        if j + 1 == len(lists[i]):
            steps.append((lo, hi, i, None, best))
            return steps
        nxt = lists[i][j + 1]
        steps.append((lo, hi, i, nxt, best))
        hi = max(hi, nxt)
        heappush(heap, (nxt, i, j + 1))
