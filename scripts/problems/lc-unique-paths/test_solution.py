import itertools
import random
from math import comb

import pytest

from solution import (all_paths, memo_calls, paths_comb, paths_memo, paths_plain, paths_table, plain_calls_grid,
                      plain_calls_total, row_off_by_one, row_trace, row_updates, table_trace, unique_paths)

RUNGS = [paths_plain, paths_memo, paths_table, unique_paths, paths_comb]
FAST = [paths_memo, paths_table, unique_paths, paths_comb]


def brute(m, n):
    """Independent check: choose which of the m - 1 + n - 1 moves go down, by listing every choice."""
    moves = m + n - 2
    total = 0
    for downs in itertools.combinations(range(moves), m - 1):
        total += 1
    return total


def by_walking(m, n):
    """Independent check: an explicit stack walk that counts every path to the corner."""
    stack, total = [(0, 0)], 0
    while stack:
        r, c = stack.pop()
        if (r, c) == (m - 1, n - 1):
            total += 1
            continue
        if r + 1 < m:
            stack.append((r + 1, c))
        if c + 1 < n:
            stack.append((r, c + 1))
    return total


# ---------- official examples ----------
@pytest.mark.parametrize("m, n, want", [(3, 7, 28), (3, 2, 3)])
def test_official(m, n, want):
    for f in RUNGS:
        assert f(m, n) == want, f.__name__


def test_official_example_two_paths():
    assert sorted(all_paths(3, 2)) == sorted(["RDD", "DDR", "DRD"])


# ---------- edge cases from The rules ----------
def test_single_row_and_column_have_one_path():
    for k in (1, 2, 7, 100):
        for f in RUNGS:
            assert f(1, k) == 1, (f.__name__, k)
            assert f(k, 1) == 1, (f.__name__, k)


def test_one_by_one():
    for f in RUNGS:
        assert f(1, 1) == 1, f.__name__


def test_swapping_rows_and_columns_changes_nothing():
    for m in range(1, 12):
        for n in range(1, 12):
            assert unique_paths(m, n) == unique_paths(n, m)


def test_largest_inputs_under_the_answer_limit():
    # the answer is at most 2 * 10**9; the largest square grid that fits is 17 by 17
    assert unique_paths(17, 17) == comb(32, 16) == 601_080_390 <= 2 * 10**9
    assert unique_paths(18, 18) == comb(34, 17) > 2 * 10**9
    for f in FAST:
        assert f(17, 17) == 601_080_390, f.__name__
    # 100 by 100 is allowed by the constraints, and the fast rungs still agree
    big = comb(198, 99)
    for f in FAST:
        assert f(100, 100) == big, f.__name__
    assert unique_paths(3, 100) == comb(101, 2) and unique_paths(100, 2) == 100


# ---------- the numbers on the cards ----------
def test_problem_card_two_by_four():
    paths = all_paths(2, 4)
    assert sorted(paths) == sorted(["RRRD", "RRDR", "RDRR", "DRRR"])
    assert len(paths) == 4 == paths_comb(2, 4)
    # why it works: grouped by the last move
    ends_down = [p for p in paths if p[-1] == "D"]
    ends_right = [p for p in paths if p[-1] == "R"]
    assert ends_down == ["RRRD"] and len(ends_right) == 3
    assert len(ends_down) == unique_paths(1, 4) and len(ends_right) == unique_paths(2, 3)
    assert sorted(p[:-1] for p in ends_right) == sorted(all_paths(2, 3))
    assert sorted(p[:-1] for p in ends_down) == sorted(all_paths(1, 4))


def test_main_example_four_by_five():
    for f in RUNGS:
        assert f(4, 5) == 35
    grid, reads = table_trace(4, 5)
    assert grid == [[1, 1, 1, 1, 1], [1, 2, 3, 4, 5], [1, 3, 6, 10, 15], [1, 4, 10, 20, 35]]
    assert len(all_paths(4, 5)) == 35 == brute(4, 5) == by_walking(4, 5)
    assert reads[(1, 1)] == ((0, 1), (1, 0))
    assert reads[(3, 4)] == ((2, 4), (3, 3))
    assert len(reads) == 12
    # every path has three downs and four rights
    assert all(p.count("D") == 3 and p.count("R") == 4 for p in all_paths(4, 5))


def test_sample_paths_on_the_bigger_grid_are_real_paths():
    paths = set(all_paths(4, 5))
    for p in ["RRRRDDD", "DDDRRRR", "RDRDRDR", "DRRDRRD"]:
        assert p in paths


def test_quiz_numbers():
    # think-before-you-tap: a real cell of the four by five grid, with four paths above and six to its left
    grid, _ = table_trace(4, 5)
    assert grid[1][3] == 4 and grid[2][2] == 6 and grid[2][3] == 10 == 4 + 6
    # the single-row quiz question
    assert unique_paths(1, 7) == 1 and unique_paths(6, 1) == 1


def test_cost_card_calls():
    calls = plain_calls_grid(4, 5)
    assert calls == [[0, 10, 6, 3, 1], [10, 10, 6, 3, 1], [4, 4, 3, 2, 1], [1, 1, 1, 1, 1]]
    assert sum(map(sum, calls)) == plain_calls_total(4, 5) == 69
    assert plain_calls_total(17, 17) == 1_202_160_779
    assert plain_calls_total(17, 17) > 10**9
    # memo asks about each cell once: two asks per inner cell plus the first
    assert memo_calls(4, 5) == 25 == 1 + 2 * (3 * 4)
    # the table has m * n cells, the row has n cells
    assert 17 * 17 == 289


def test_second_ask_in_the_wave():
    # the corner asks above and left; cell (2, 3) in 0-based rows is asked by both (1, 3)... check the first repeat
    calls = plain_calls_grid(4, 5)
    assert calls[2][3] == 2 and calls[3][3] == 1 and calls[2][4] == 1
    # (2, 3) is asked by (3, 3) and by (2, 4)
    assert calls[2][3] == calls[3][3] + calls[2][4]


def test_row_trace_four_by_five():
    assert row_trace(4, 5) == [[1, 1, 1, 1, 1], [1, 2, 3, 4, 5], [1, 3, 6, 10, 15], [1, 4, 10, 20, 35]]
    ups = row_updates(4, 5)
    assert len(ups) == 12
    assert ups[0] == (1, 1, 1, 1, 2) and ups[3] == (1, 4, 1, 4, 5)
    assert ups[-1] == (3, 4, 15, 20, 35)
    # the new value is the old value (the cell above) plus the left value (just updated)
    assert all(new == old + left for _, _, old, left, new in ups)


def test_comb_slots():
    # seven moves, three of them down
    assert comb(7, 3) == 35 and 7 * 6 * 5 // (3 * 2 * 1) == 35
    assert comb(7, 3) == comb(7, 4)


def test_watch_out_bug():
    # starting the inner loop at 0 makes row[0] += row[-1], which reads the last cell
    assert row_off_by_one(1, 5) == 1 == unique_paths(1, 5)
    assert row_off_by_one(2, 3) == 4 != unique_paths(2, 3) == 3
    assert row_off_by_one(4, 5) != 35
    assert row_off_by_one(3, 7) != 28


# ---------- random cases against the brute force ----------
def test_random_against_brute():
    rng = random.Random(62)
    for _ in range(1200):
        m, n = rng.randint(1, 8), rng.randint(1, 8)
        want = brute(m, n)
        for f in RUNGS:
            assert f(m, n) == want, (f.__name__, m, n)
        assert by_walking(m, n) == want
        assert len(all_paths(m, n)) == want


def test_random_larger_against_formula():
    rng = random.Random(7)
    for _ in range(1200):
        m, n = rng.randint(1, 100), rng.randint(1, 100)
        want = comb(m + n - 2, m - 1)
        for f in FAST:
            assert f(m, n) == want, (f.__name__, m, n)


def test_the_cell_rule_holds_everywhere():
    for m in range(2, 12):
        for n in range(2, 12):
            assert unique_paths(m, n) == unique_paths(m - 1, n) + unique_paths(m, n - 1)
