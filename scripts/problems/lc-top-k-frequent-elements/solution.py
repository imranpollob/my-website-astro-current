"""Top K Frequent Elements (LeetCode 347): every rung as its own function."""
import heapq
from collections import Counter


def top_k_sort(nums, k):
    """The obvious way: count every value, sort all of them by count, take the first k."""
    count = Counter(nums)
    ranked = sorted(count, key=count.get, reverse=True)
    return ranked[:k]


def top_k_heap(nums, k):
    """Keep only the best k (count, value) pairs in a min heap."""
    count = Counter(nums)
    heap = []
    for x, c in count.items():
        if len(heap) < k:
            heapq.heappush(heap, (c, x))
        elif c > heap[0][0]:
            heapq.heapreplace(heap, (c, x))
    return [x for c, x in heap]


def top_k_buckets(nums, k):
    """Use the count as an address: bucket c holds the values seen c times."""
    count = Counter(nums)
    n = len(nums)
    buckets = [[] for _ in range(n + 1)]
    for x, c in count.items():
        buckets[c].append(x)
    out = []
    for c in range(n, 0, -1):
        out.extend(buckets[c])
        if len(out) >= k:
            return out[:k]


def top_k_buckets_too_small(nums, k):
    """The bug: n buckets instead of n plus one. A list of one repeated value needs bucket n."""
    count = Counter(nums)
    buckets = [[] for _ in range(len(nums))]
    for x, c in count.items():
        buckets[c].append(x)
    out = []
    for c in range(len(nums) - 1, 0, -1):
        out.extend(buckets[c])
        if len(out) >= k:
            return out[:k]


# ---------- traces that the walks draw ----------
def trace_count(nums):
    """One event per number: (position, value, count of that value after this step, map after the step)."""
    count, events = {}, []
    for i, x in enumerate(nums):
        count[x] = count.get(x, 0) + 1
        events.append((i, x, count[x], dict(count)))
    return events


def trace_sort(nums, k):
    """The map in first-seen order, and the ranking (value, count) after sorting by count, biggest first."""
    count = Counter(nums)
    first_seen = list(count.items())
    ranked = [(x, count[x]) for x in sorted(count, key=count.get, reverse=True)]
    return first_seen, ranked, ranked[:k]


def trace_heap(nums, k):
    """One event per distinct value, in first-seen order:
    (value, count, action, evicted, heap after) with action 'push', 'replace' or 'skip';
    evicted is the (count, value) pair pushed out, or None. The heap is shown sorted, smallest count first."""
    count = Counter(nums)
    heap, events = [], []
    for x, c in count.items():
        if len(heap) < k:
            heapq.heappush(heap, (c, x))
            events.append((x, c, "push", None, sorted(heap)))
        elif c > heap[0][0]:
            old = heapq.heapreplace(heap, (c, x))
            events.append((x, c, "replace", old, sorted(heap)))
        else:
            events.append((x, c, "skip", None, sorted(heap)))
    return events


def trace_buckets(nums, k):
    """Fill events (value, count), then read events (count, bucket contents, collected so far)."""
    count = Counter(nums)
    buckets = [[] for _ in range(len(nums) + 1)]
    fills = []
    for x, c in count.items():
        buckets[c].append(x)
        fills.append((x, c))
    reads, out = [], []
    for c in range(len(nums), 0, -1):
        out.extend(buckets[c])
        reads.append((c, list(buckets[c]), list(out)))
        if len(out) >= k:
            break
    return fills, reads, out[:k], buckets
