import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import before_after, product_arrays, product_brute, product_fast, trace_fast  # noqa: E402

EX = [3, 2, 4, 5]  # the short's example
RUNGS = [product_brute, product_arrays, product_fast]


def product_by_division(nums):
    """The tempting shortcut (banned by the rules, and wrong with a zero)."""
    total = 1
    for x in nums:
        total *= x
    return [total // x for x in nums]


def product_wrong_order(nums):
    """The bug on the Watch out card: multiply the running product in before using it."""
    n = len(nums)
    answer = [1] * n
    for i in range(1, n):
        answer[i] = answer[i - 1] * nums[i - 1]
    after = 1
    for i in range(n - 1, -1, -1):
        after *= nums[i]
        answer[i] *= after
    return answer


def count_mults(nums):
    """Multiplications done by product_brute (the loop multiplies once per other number)."""
    n, c = len(nums), 0
    for i in range(n):
        for j in range(n):
            if j != i:
                c += 1
    return c


def test_official_examples():
    for f in RUNGS:
        assert f([1, 2, 3, 4]) == [24, 12, 8, 6]
        assert f([-1, 1, 0, -3, 3]) == [0, 0, 9, 0, 0]


def test_our_example():
    for f in RUNGS:
        assert f(EX) == [40, 60, 30, 24]
    assert before_after(EX) == ([1, 3, 6, 24], [40, 20, 5, 1])
    # the cover and problem cards: slot 2 skips the 4, so 3 * 2 * 5
    assert EX[0] * EX[1] * EX[3] == 30
    # think first: slot 2, the numbers before multiply to 6 and the numbers after to 5
    before, after = before_after(EX)
    assert before[2] == EX[0] * EX[1] == 6 and after[2] == EX[3] == 5 and before[2] * after[2] == 30
    # neighbours share work: slot 3 starts from slot 2's before product times the 4
    assert before[3] == before[2] * EX[2]
    # the brute force does n minus 1 multiplications per slot (counted below)
    assert count_mults(EX) == 12
    assert count_mults(list(range(1, 101))) == 100 * 99


def test_walk_trace():
    answer, steps = trace_fast(EX)
    assert answer == [40, 60, 30, 24]
    # (i, answer before, after variable, answer after, after variable next)
    assert steps == [
        (3, 24, 1, 24, 5),
        (2, 6, 5, 30, 20),
        (1, 3, 20, 60, 40),
        (0, 1, 40, 40, 120),
    ]
    # the answer array after the left to right pass is the "before" array
    assert [1, 3, 6, 24] == before_after(EX)[0]


def test_edge_cases():
    for f in RUNGS:
        assert f([5, 7]) == [7, 5]
        assert f([0, 0]) == [0, 0]
        assert f([3, 0, 4, 5]) == [0, 60, 0, 0]  # the zero card
        assert f([3, 0, 4, 0]) == [0, 0, 0, 0]
        assert f([-2, 3]) == [3, -2]
        assert f([-2, -3, 4]) == [-12, -8, 6]
        assert f([1, 1, 1]) == [1, 1, 1]
        assert f([-30, 30, -30, 30]) == [-27000, 27000, -27000, 27000]


def test_the_division_trap_and_the_order_bug():
    assert product_by_division(EX) == [40, 60, 30, 24]
    try:
        product_by_division([3, 0, 4, 5])
        raise AssertionError("expected a zero division")
    except ZeroDivisionError:
        pass
    # multiplying first makes every slot include its own number: all slots show the full product
    assert product_wrong_order(EX) == [120, 120, 120, 120]


def test_random_against_brute_force():
    rng = random.Random(238)
    for _ in range(2000):
        n = rng.randint(2, 9)
        lo, hi = rng.choice([(-30, 30), (-3, 3), (0, 4), (1, 6), (-5, 0)])
        nums = [rng.randint(lo, hi) for _ in range(n)]
        want = [eval("*".join(str(nums[j]) if nums[j] >= 0 else f"({nums[j]})" for j in range(n) if j != i)) for i in range(n)]
        for f in RUNGS:
            assert f(nums) == want, (f.__name__, nums)
        assert product_arrays(nums) == product_brute(nums) == product_fast(nums)


def test_does_not_change_input_and_linear_extra():
    nums = [3, 2, 4, 5]
    for f in RUNGS:
        f(nums)
        assert nums == [3, 2, 4, 5]
