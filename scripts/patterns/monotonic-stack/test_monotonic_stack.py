import random
from monotonic_stack import next_greater, daily_temperatures, largest_rectangle

NUMS = [5, 2, 1, 4, 6, 3]
TEMPS = [70, 68, 66, 71, 69, 73]
BARS = [2, 4, 5, 3]


def brute_next_greater(nums):
    out = []
    for i, x in enumerate(nums):
        out.append(next((y for y in nums[i + 1:] if y > x), -1))
    return out


def brute_checks(nums):
    checks = 0
    for i, x in enumerate(nums):
        for y in nums[i + 1:]:
            checks += 1
            if y > x:
                break
    return checks


def brute_wait(temps):
    out = []
    for i, t in enumerate(temps):
        out.append(next((j - i for j in range(i + 1, len(temps)) if temps[j] > t), 0))
    return out


def brute_rect(h):
    return max((min(h[i:j + 1]) * (j - i + 1) for i in range(len(h)) for j in range(i, len(h))), default=0)


def test_examples():
    assert next_greater(NUMS) == [6, 4, 4, 6, -1, -1]
    assert daily_temperatures(TEMPS) == [3, 2, 1, 2, 1, 0]
    assert largest_rectangle(BARS) == 9


def test_edges():
    assert next_greater([]) == []
    assert next_greater([7]) == [-1]
    assert next_greater([2, 2]) == [-1, -1]
    assert next_greater([1, 2, 3]) == [2, 3, -1]
    assert next_greater([3, 2, 1]) == [-1, -1, -1]
    assert daily_temperatures([]) == []
    assert daily_temperatures([50, 50, 51]) == [2, 1, 0]
    assert largest_rectangle([]) == 0
    assert largest_rectangle([0]) == 0
    assert largest_rectangle([3, 3, 3]) == 9
    assert largest_rectangle([1, 2, 3, 4]) == 6


def test_random_against_brute():
    rng = random.Random(19)
    for _ in range(3000):
        n = rng.randint(0, 12)
        nums = [rng.randint(0, 5) for _ in range(n)]
        assert next_greater(nums) == brute_next_greater(nums)
        assert daily_temperatures(nums) == brute_wait(nums)
        assert largest_rectangle(nums) == brute_rect(nums)


def test_pushes_and_pops_at_most_n_each():
    rng = random.Random(7)
    for _ in range(1000):
        nums = [rng.randint(0, 9) for _ in range(rng.randint(0, 30))]
        pushes = pops = 0
        stack = []
        for i, x in enumerate(nums):
            while stack and nums[stack[-1]] < x:
                stack.pop(); pops += 1
            stack.append(i); pushes += 1
        assert pushes == len(nums) and pops <= len(nums)


def test_walk_trace():
    # the order of events the walk animation shows
    events, stack = [], []
    for i, x in enumerate(NUMS):
        while stack and NUMS[stack[-1]] < x:
            j = stack.pop(); events.append(("pop", NUMS[j], x))
        stack.append(i); events.append(("push", x))
    assert events == [("push", 5), ("push", 2), ("push", 1), ("pop", 1, 4), ("pop", 2, 4), ("push", 4),
                      ("pop", 4, 6), ("pop", 5, 6), ("push", 6), ("push", 3)]
    assert [NUMS[j] for j in stack] == [6, 3]


def test_figure_numbers():
    # the obvious way: checks on the example, and a falling list of six
    assert brute_checks(NUMS) == 9
    assert brute_checks([6, 5, 4, 3, 2, 1]) == 15
    n = 100_000
    assert n * (n - 1) // 2 == 4_999_950_000  # about five billion on a falling list
    # the variants card: stock span and nearest smaller on the left
    span = lambda p: [next((i - j for j in range(i - 1, -1, -1) if p[j] > p[i]), i + 1) for i in range(len(p))]
    assert span([30, 20, 25, 40]) == [1, 1, 2, 4]
    left_smaller = lambda a: [next((a[j] for j in range(i - 1, -1, -1) if a[j] < a[i]), None) for i in range(len(a))]
    assert left_smaller([4, 6, 5, 7]) == [None, 4, 4, 5]


def test_daily_trace():
    events, stack = [], []
    for day, t in enumerate(TEMPS):
        while stack and TEMPS[stack[-1]] < t:
            prev = stack.pop(); events.append(("pop", prev, day, day - prev))
        stack.append(day)
    assert events == [("pop", 2, 3, 1), ("pop", 1, 3, 2), ("pop", 0, 3, 3), ("pop", 4, 5, 1), ("pop", 3, 5, 2)]
    assert stack == [5]


def test_histogram_trace():
    # (popped height, left, right, width, area) for each pop, in order
    pops, stack = [], []
    for i, h in enumerate(BARS + [0]):
        while stack and BARS[stack[-1]] >= h:
            top = stack.pop()
            left = stack[-1] + 1 if stack else 0
            pops.append((BARS[top], left, i - 1, i - left, BARS[top] * (i - left)))
        stack.append(i)
    assert pops == [(5, 2, 2, 1, 5), (4, 1, 2, 2, 8), (3, 1, 3, 3, 9), (2, 0, 3, 4, 8)]
