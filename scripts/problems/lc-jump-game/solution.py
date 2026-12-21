"""Jump Game: every rung, as its own function. Python 3.12."""


def can_jump_plain(nums):
    """Rung 1: from a cell, try every jump, and ask again from where it lands."""
    last = len(nums) - 1

    def reach(i):
        if i == last:
            return True
        for step in range(1, nums[i] + 1):
            if i + step <= last and reach(i + step):
                return True
        return False

    return reach(0)


def can_jump_table(nums):
    """Rung 2: from the right, mark each cell good if one jump lands on a good cell."""
    last = len(nums) - 1
    good = [False] * len(nums)
    good[last] = True
    for i in range(last - 1, -1, -1):
        for j in range(i + 1, min(last, i + nums[i]) + 1):
            if good[j]:
                good[i] = True
                break
    return good[0]


def can_jump(nums):
    """Rung 3: sweep left to right, tracking the farthest cell you can reach."""
    far = 0
    for i, n in enumerate(nums):
        if i > far:
            return False
        far = max(far, i + n)
    return True


def can_jump_no_check(nums):
    """The bug: it forgets to stop at a cell that cannot be reached."""
    far = 0
    for i, n in enumerate(nums):
        far = max(far, i + n)
    return far >= len(nums) - 1


# ---------- traces the animations show ----------
def plain_calls(nums):
    """Every call of the plain rung, in order, as (cell, depth). Stops at the first success."""
    last = len(nums) - 1
    out = []

    def reach(i, depth):
        out.append((i, depth))
        if i == last:
            return True
        for step in range(1, nums[i] + 1):
            if i + step <= last and reach(i + step, depth + 1):
                return True
        return False

    reach(0, 0)
    return out


def worst_calls(n):
    """Calls the plain rung makes on [n-2, n-3, ..., 1, 0, 0]: a no answer with every jump open."""
    nums = list(range(n - 2, -1, -1)) + [0]
    return len(plain_calls(nums)), nums


def table_trace(nums):
    """For each cell from the right: (cell, cells looked at, first good one found or None, good)."""
    last = len(nums) - 1
    good = [False] * len(nums)
    good[last] = True
    steps = [(last, [], None, True)]
    for i in range(last - 1, -1, -1):
        looked, hit = [], None
        for j in range(i + 1, min(last, i + nums[i]) + 1):
            looked.append(j)
            if good[j]:
                hit = j
                good[i] = True
                break
        steps.append((i, looked, hit, good[i]))
    return good, steps


def table_checks(n):
    """Looks the table makes on [n-2, ..., 1, 0, 0]: every cell scans all the way to cell n-2."""
    return (n - 2) * (n - 1) // 2


def sweep_trace(nums):
    """For each cell visited: (cell, far before, far after, verdict). verdict: None, True or False."""
    far = 0
    last = len(nums) - 1
    steps = []
    for i, n in enumerate(nums):
        if i > far:
            steps.append((i, far, far, False))
            return steps
        before = far
        far = max(far, i + n)
        steps.append((i, before, far, True if far >= last else None))
        if far >= last:
            return steps
    return steps
