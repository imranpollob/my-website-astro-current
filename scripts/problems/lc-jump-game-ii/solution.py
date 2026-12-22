"""Jump Game II: every rung, as its own function. Python 3.12."""


def jump_plain(nums):
    """Rung 1: try every jump, ask again from where it lands, keep the fewest."""
    last = len(nums) - 1

    def fewest(i):
        if i == last:
            return 0
        best = len(nums)
        for j in range(i + 1, min(last, i + nums[i]) + 1):
            best = min(best, 1 + fewest(j))
        return best

    return fewest(0)


def jump_table(nums):
    """Rung 2: from the right, save the fewest jumps needed from each cell."""
    last = len(nums) - 1
    best = [len(nums)] * len(nums)
    best[last] = 0
    for i in range(last - 1, -1, -1):
        for j in range(i + 1, min(last, i + nums[i]) + 1):
            best[i] = min(best[i], 1 + best[j])
    return best[0]


def jump(nums):
    """Rung 3: count one jump for each run of cells, in one sweep."""
    jumps = end = far = 0
    for i in range(len(nums) - 1):
        far = max(far, i + nums[i])
        if i == end:
            jumps += 1
            end = far
    return jumps


def jump_path(nums):
    """The same sweep, also remembering which cell set each new reach."""
    far = end = pick = 0
    path = [0]
    for i in range(len(nums) - 1):
        if i + nums[i] > far:
            far, pick = i + nums[i], i
        if i == end:
            if pick != path[-1]:
                path.append(pick)
            end = far
    if len(nums) > 1:
        path.append(len(nums) - 1)
    return path


def jump_past_end(nums):
    """The bug: it also visits the last cell, and may count one jump too many."""
    jumps = end = far = 0
    for i in range(len(nums)):
        far = max(far, i + nums[i])
        if i == end:
            jumps += 1
            end = far
    return jumps


# ---------- traces the animations show ----------
def longest_jumps(nums):
    """The cells visited when every jump is as long as it can be."""
    last = len(nums) - 1
    path = [0]
    while path[-1] < last:
        i = path[-1]
        assert nums[i] > 0, "stuck"
        path.append(min(last, i + nums[i]))
    return path


def plain_calls(nums):
    """Every call of the plain rung, in order, as (cell, parent call, answer)."""
    last = len(nums) - 1
    out = []

    def fewest(i, parent):
        k = len(out)
        out.append([i, parent, None])
        best = 0 if i == last else len(nums)
        for j in range(i + 1, min(last, i + nums[i]) + 1):
            best = min(best, 1 + fewest(j, k))
        out[k][2] = best
        return best

    fewest(0, None)
    return [tuple(c) for c in out]


def worst_calls(n):
    """Calls the plain rung makes on n cells when every cell can jump to the end."""
    return len(plain_calls(list(range(n - 1, -1, -1))))


def table_trace(nums):
    """Saved answers, and for each cell from the right: (cell, cells looked at, answer)."""
    last = len(nums) - 1
    best = [len(nums)] * len(nums)
    best[last] = 0
    steps = [(last, [], 0)]
    for i in range(last - 1, -1, -1):
        looked = list(range(i + 1, min(last, i + nums[i]) + 1))
        for j in looked:
            best[i] = min(best[i], 1 + best[j])
        steps.append((i, looked, best[i]))
    return best, steps


def table_looks(nums):
    """How many cells the table rung looks at."""
    return sum(len(looked) for _, looked, _ in table_trace(nums)[1])


def sweep_trace(nums):
    """For each cell visited: (cell, far, jumps, end), after the cell is handled."""
    jumps = end = far = 0
    steps = []
    for i in range(len(nums) - 1):
        far = max(far, i + nums[i])
        if i == end:
            jumps += 1
            end = far
        steps.append((i, far, jumps, end))
    return steps
