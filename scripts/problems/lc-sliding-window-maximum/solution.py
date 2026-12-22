"""Three ways to report the biggest number in every window of size k."""
from collections import deque
from heapq import heappop, heappush


def max_window_brute(nums, k):
    answer = []
    for start in range(len(nums) - k + 1):
        best = nums[start]
        for i in range(start, start + k):
            best = max(best, nums[i])
        answer.append(best)
    return answer


def max_window_heap(nums, k):
    heap, answer = [], []
    for i, num in enumerate(nums):
        heappush(heap, (-num, i))
        if i >= k - 1:
            while heap[0][1] <= i - k:
                heappop(heap)
            answer.append(-heap[0][0])
    return answer


def max_window(nums, k):
    line = deque()
    answer = []
    for i, num in enumerate(nums):
        if line and line[0] <= i - k:
            line.popleft()
        while line and nums[line[-1]] < num:
            line.pop()
        line.append(i)
        if i >= k - 1:
            answer.append(nums[line[0]])
    return answer


def trace(nums, k):
    """The steps of max_window: (i, position aged out or None, positions beaten, line after, answer or None)."""
    line, steps = [], []
    for i, num in enumerate(nums):
        out = line.pop(0) if line and line[0] <= i - k else None
        beaten = []
        while line and nums[line[-1]] < num:
            beaten.append(line.pop())
        line.append(i)
        steps.append((i, out, beaten, line[:], nums[line[0]] if i >= k - 1 else None))
    return steps


def trace_heap(nums, k):
    """The steps of max_window_heap: (i, heap after the push, stale positions popped, heap after, answer or None)."""
    heap, steps = [], []
    for i, num in enumerate(nums):
        heappush(heap, (-num, i))
        pushed, popped = [p for _, p in heap], []
        if i >= k - 1:
            while heap[0][1] <= i - k:
                popped.append(heappop(heap)[1])
        steps.append((i, pushed, popped, [p for _, p in heap], -heap[0][0] if i >= k - 1 else None))
    return steps


def max_window_values(nums, k):
    """The bug on the Watch out card: the line holds values and also drops equal ones."""
    line, answer = deque(), []
    for i, num in enumerate(nums):
        if i >= k and line and line[0] == nums[i - k]:
            line.popleft()
        while line and line[-1] <= num:
            line.pop()
        line.append(num)
        if i >= k - 1:
            answer.append(line[0])
    return answer
