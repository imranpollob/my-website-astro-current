import itertools, math, random
import dynamic_programming as dp
from dynamic_programming import ways, ways_memo, ways_table, ways_two, grid_paths


def brute_stairs(n):
    """Count sequences of 1s and 2s that sum to n, by listing them."""
    count = 0
    for k in range(n + 1):
        for seq in itertools.product((1, 2), repeat=k):
            if sum(seq) == n:
                count += 1
    return count


def brute_grid(rows, cols):
    """Count right/down move strings from the top-left to the bottom-right cell."""
    moves = "R" * (cols - 1) + "D" * (rows - 1)
    return len(set(itertools.permutations(moves)))


def calls_of(name, n, *extra):
    """Run dp.<name>(n) and return (result, list of n for every call, in call order)."""
    orig = getattr(dp, name)
    seen = []

    def wrapped(m, *a):
        seen.append(m)
        return orig(m, *a)

    setattr(dp, name, wrapped)
    try:
        res = wrapped(n, *extra)
    finally:
        setattr(dp, name, orig)
    return res, seen


def test_example():
    assert ways(5) == ways_memo(5, {}) == ways_table(5) == ways_two(5) == 8
    assert brute_stairs(5) == 8
    assert grid_paths(3, 4) == 10 == brute_grid(3, 4)


def test_edges():
    for f in (ways, ways_table, ways_two):
        assert f(0) == 1 and f(1) == 1 and f(2) == 2
    assert ways_memo(0, {}) == 1 and ways_memo(1, {}) == 1
    assert grid_paths(1, 1) == 1 and grid_paths(1, 7) == 1 and grid_paths(5, 1) == 1


def test_stairs_against_brute():
    for n in range(0, 16):
        b = brute_stairs(n)
        assert ways(n) == ways_memo(n, {}) == ways_table(n) == ways_two(n) == b


def test_random_large():
    rng = random.Random(7)
    for _ in range(1000):
        n = rng.randint(0, 300)
        t = ways_table(n)
        # independent count: choose which k of the n - k moves are two-stair moves
        oracle = sum(math.comb(n - k, k) for k in range(n // 2 + 1))
        assert ways_two(n) == t == ways_memo(n, {}) == oracle
        if n >= 2:
            assert t == ways_table(n - 1) + ways_table(n - 2)
    # stairs count is the Fibonacci number F(n + 1) (Wikipedia: Fibonacci sequence)
    a, b = 0, 1
    for n in range(0, 60):
        a, b = b, a + b
        assert ways_two(n) == a


def test_random_grid():
    rng = random.Random(8)
    for _ in range(1000):
        r, c = rng.randint(1, 6), rng.randint(1, 6)
        assert grid_paths(r, c) == math.comb(r + c - 2, r - 1)
    for r in range(1, 5):
        for c in range(1, 5):
            assert grid_paths(r, c) == brute_grid(r, c)


def test_plain_call_tree():
    res, seen = calls_of("ways", 5)
    assert res == 8 and len(seen) == 15
    # depth-first order of the call tree on the cards
    assert seen == [5, 4, 3, 2, 1, 0, 1, 2, 1, 0, 3, 2, 1, 0, 1]
    assert seen.count(3) == 2 and seen.count(2) == 3
    res, seen = calls_of("ways", 30)
    assert len(seen) == 2_692_537


def test_memo_calls():
    memo = {}
    res, seen = calls_of("ways_memo", 5, memo)
    assert res == 8 and seen == [5, 4, 3, 2, 1, 0, 1, 2, 3]
    assert memo == {2: 2, 3: 3, 4: 5, 5: 8}
    res, seen = calls_of("ways_memo", 30, {})
    assert len(seen) == 59


def table_trace(n):
    table = [1] * (n + 1)
    steps = 0
    for i in range(2, n + 1):
        table[i] = table[i - 1] + table[i - 2]
        steps += 1
    return table, steps


def test_table_trace():
    table, steps = table_trace(5)
    assert table == [1, 1, 2, 3, 5, 8] and steps == 4
    assert table_trace(30)[1] == 29


def test_two_values_trace():
    prev, cur, pairs = 1, 1, [(1, 1)]
    for _ in range(5 - 1):
        prev, cur = cur, prev + cur
        pairs.append((prev, cur))
    assert pairs == [(1, 1), (1, 2), (2, 3), (3, 5), (5, 8)]


def test_grid_trace():
    rows, cols = 3, 4
    g = [[1] * cols for _ in range(rows)]
    order = []
    for r in range(1, rows):
        for c in range(1, cols):
            g[r][c] = g[r - 1][c] + g[r][c - 1]
            order.append((r, c, g[r][c]))
    assert g == [[1, 1, 1, 1], [1, 2, 3, 4], [1, 3, 6, 10]]
    assert [v for _, _, v in order] == [2, 3, 4, 3, 6, 10]


def lcs(a, b):
    t = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            t[i][j] = t[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(t[i - 1][j], t[i][j - 1])
    return t[len(a)][len(b)]


def edit(a, b):
    t = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            t[i][j] = min(t[i - 1][j] + 1, t[i][j - 1] + 1, t[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    return t[len(a)][len(b)]


def test_variant_examples():
    # the Where it shows up card: cake and lake share "ake"; cat to cut is one change
    assert lcs("cake", "lake") == 3 and "ake" in "cake" and "ake" in "lake"
    assert edit("cat", "cut") == 1
    assert lcs("xabcd", "yazc") == 2  # the USACO Guide example
