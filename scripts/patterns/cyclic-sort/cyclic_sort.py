def find_error(nums):
    i = 0
    while i < len(nums):
        j = nums[i] - 1
        if nums[i] != nums[j]:
            nums[i], nums[j] = nums[j], nums[i]
        else:
            i += 1
    for i, v in enumerate(nums):
        if v != i + 1:
            return v, i + 1


def missing_number(nums):
    i, n = 0, len(nums)
    while i < n:
        j = nums[i]
        if j < n and nums[i] != nums[j]:
            nums[i], nums[j] = nums[j], nums[i]
        else:
            i += 1
    for i in range(n):
        if nums[i] != i:
            return i
    return n


def place_trace(nums, base=1, n=None):
    """Same loop as above, recording events for the figures and the tests.
    base=1: number k lives at index k - 1. base=0: number k lives at index k, n has no home."""
    a, ev, i = list(nums), [], 0
    n = len(a) if n is None else n
    while i < len(a):
        j = a[i] - base
        if 0 <= j < len(a) and a[i] != a[j]:
            ev.append(("swap", i, j))
            a[i], a[j] = a[j], a[i]
        else:
            ev.append(("step", i, a[i]))
            i += 1
    return ev, a
