import itertools
import random

from knapsack import knapsack, knapsack_row, can_split

ITEMS = [(2, 3), (3, 5), (4, 6)]  # A, B, C as (weight, value)
CAP = 6


def brute(items, cap):
    best = 0
    for pick in itertools.product([0, 1], repeat=len(items)):
        w = sum(it[0] for it, p in zip(items, pick) if p)
        v = sum(it[1] for it, p in zip(items, pick) if p)
        if w <= cap:
            best = max(best, v)
    return best


def brute_split(nums):
    total = sum(nums)
    return any(2 * sum(c) == total
               for k in range(len(nums) + 1)
               for c in itertools.combinations(nums, k))


def table(items, cap):
    """The full table plus the choice made in each cell, as the walk shows it."""
    rows, kinds = [[0] * (cap + 1)], []
    for w, v in items:
        above, row, kind = rows[-1], [], []
        for c in range(cap + 1):
            if w > c:
                row.append(above[c]); kind.append("nofit")
            else:
                skip, take = above[c], above[c - w] + v
                assert skip != take
                row.append(max(skip, take)); kind.append("take" if take > skip else "skip")
        rows.append(row); kinds.append(kind)
    return rows, kinds


def test_example():
    assert knapsack(ITEMS, CAP) == 9
    assert knapsack_row(ITEMS, CAP) == 9
    assert brute(ITEMS, CAP) == 9


def test_every_choice():
    # the obvious-way card: 8 choices, two too heavy, best is A with C
    out = []
    for pick in itertools.product([1, 0], repeat=3):
        w = sum(it[0] for it, p in zip(ITEMS, pick) if p)
        v = sum(it[1] for it, p in zip(ITEMS, pick) if p)
        out.append((pick, w, v))
    assert len(out) == 8
    assert sum(1 for _, w, _ in out if w > CAP) == 2
    fit = [o for o in out if o[1] <= CAP]
    assert max(fit, key=lambda o: o[2]) == ((1, 0, 1), 6, 9)
    assert sorted(v for _, w, v in fit).count(9) == 1


def test_table_trace():
    rows, kinds = table(ITEMS, CAP)
    assert rows == [[0, 0, 0, 0, 0, 0, 0],
                    [0, 0, 3, 3, 3, 3, 3],
                    [0, 0, 3, 5, 5, 8, 8],
                    [0, 0, 3, 5, 6, 8, 9]]
    assert kinds[0] == ["nofit"] * 2 + ["take"] * 5
    assert kinds[1] == ["nofit"] * 3 + ["take"] * 4
    assert kinds[2] == ["nofit"] * 4 + ["take", "skip", "take"]
    # the "why it works" cells
    assert rows[2][5] == 8                       # skip C at five: 8
    assert rows[2][2] + 6 == 9                   # take C at six: 6 + 3
    assert rows[2][1] + 6 == 6 and rows[3][5] == 8  # take C at five gives 6, skip wins


def test_row_trace():
    # one row, right to left, item C updating the row after A and B
    best = [0, 0, 3, 5, 5, 8, 8]
    steps = []
    w, v = ITEMS[2]
    for c in range(CAP, w - 1, -1):
        take = best[c - w] + v
        steps.append((c, best[c - w], take, best[c]))
        best[c] = max(best[c], take)
    assert steps == [(6, 3, 9, 8), (5, 0, 6, 8), (4, 0, 6, 5)]
    assert best == [0, 0, 3, 5, 6, 8, 9]


def test_left_to_right_is_wrong():
    # item A on a row of zeros, left to right: A gets counted more than once
    best = [0] * (CAP + 1)
    w, v = ITEMS[0]
    for c in range(w, CAP + 1):
        best[c] = max(best[c], best[c - w] + v)
    assert best == [0, 0, 3, 3, 6, 6, 9]
    # and on the whole example the wrong order beats the true best
    best = [0] * (CAP + 1)
    for w, v in ITEMS:
        for c in range(w, CAP + 1):
            best[c] = max(best[c], best[c - w] + v)
    assert best[CAP] == 10 > 9


def test_split_trace():
    nums = [2, 3, 5]
    assert can_split(nums)
    can, after = [True] + [False] * 5, []
    for x in nums:
        for s in range(5, x - 1, -1):
            if can[s - x]:
                can[s] = True
        after.append(can[:])
    T, F = True, False
    assert after == [[T, F, T, F, F, F], [T, F, T, T, F, T], [T, F, T, T, F, T]]


def test_edges():
    assert knapsack([], 5) == 0 and knapsack_row([], 5) == 0
    assert knapsack([(3, 4)], 0) == 0 and knapsack_row([(3, 4)], 0) == 0
    assert knapsack([(7, 9)], 6) == 0
    assert knapsack([(6, 9)], 6) == 9
    assert can_split([]) is True
    assert can_split([1]) is False
    assert can_split([2, 5]) is False      # odd total
    assert can_split([3, 5]) is False      # even total, no split
    assert can_split([4, 4]) is True


def test_random_against_brute():
    rng = random.Random(20)
    for _ in range(3000):
        n = rng.randint(0, 9)
        items = [(rng.randint(1, 8), rng.randint(0, 15)) for _ in range(n)]
        cap = rng.randint(0, 20)
        exp = brute(items, cap)
        assert knapsack(items, cap) == exp
        assert knapsack_row(items, cap) == exp


def test_random_split_against_brute():
    rng = random.Random(21)
    for _ in range(3000):
        nums = [rng.randint(1, 12) for _ in range(rng.randint(0, 9))]
        assert can_split(nums) == brute_split(nums)
