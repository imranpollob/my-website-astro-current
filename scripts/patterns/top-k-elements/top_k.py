import heapq


def top_k_largest(nums, k):
    if k <= 0:
        return []
    heap = []
    for num in nums:
        if len(heap) < k:
            heapq.heappush(heap, num)
        elif num > heap[0]:
            heapq.heapreplace(heap, num)
    return heap


def k_closest(points, k):
    if k <= 0:
        return []
    heap = []
    for x, y in points:
        d = x * x + y * y
        if len(heap) < k:
            heapq.heappush(heap, (-d, x, y))
        elif d < -heap[0][0]:
            heapq.heapreplace(heap, (-d, x, y))
    return [(x, y) for _, x, y in heap]


# ---------- traces for the walk animations (not shown on a card) ----------

def trace(items, k, key):
    """Replay the top-k loop on a min heap ordered by key, with every swap.

    Returns a list of events, one per item:
      ("push", item, swaps)          heap not full yet; swaps sift the new item up
      ("replace", item, out, swaps)  item beats the top; the top is pushed out, item sifts down
      ("skip", item)                 item does not beat the top
    swaps are index pairs (i, j) in the heap list, in order. Also returns the heap list after each event.
    Ties break the way heapq breaks them, so for heaps of up to three items it leaves heapq's exact list (tested).
    """
    heap, events, snaps = [], [], []
    for it in items:
        if len(heap) < k:
            heap.append(it)
            i, swaps = len(heap) - 1, []
            while i > 0 and key(heap[i]) < key(heap[(i - 1) // 2]):
                p = (i - 1) // 2
                heap[i], heap[p] = heap[p], heap[i]
                swaps.append((i, p))
                i = p
            events.append(("push", it, swaps))
        elif key(it) > key(heap[0]):
            out = heap[0]
            heap[0] = it
            i, swaps = 0, []
            while True:
                c = 2 * i + 1
                if c >= len(heap):
                    break
                if c + 1 < len(heap) and not key(heap[c]) < key(heap[c + 1]):
                    c += 1
                if not key(heap[i]) < key(heap[c]):
                    heap[i], heap[c] = heap[c], heap[i]
                    swaps.append((i, c))
                    i = c
                else:
                    break
            events.append(("replace", it, out, swaps))
        else:
            events.append(("skip", it))
        snaps.append(list(heap))
    return events, snaps
