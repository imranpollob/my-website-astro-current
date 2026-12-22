import random

from solution import chain, is_happy, is_happy_seen, square_sum, trace

MAX_N = 2**31 - 1
LOOP = [4, 16, 37, 58, 89, 145, 42, 20]


def digits_sum(n):
    return sum(int(c) ** 2 for c in str(n))


def brute(n):
    # straight from the statement: repeat the process far longer than any chain can be
    for _ in range(1000):
        if n == 1:
            return True
        n = digits_sum(n)
    return False


def check(n, want):
    assert brute(n) is want
    assert is_happy_seen(n) is want
    assert is_happy(n) is want


def test_official_examples():
    check(19, True)
    check(2, False)


def test_our_examples():
    check(23, True)
    check(7, True)
    check(5, False)


def test_edge_cases():
    check(1, True)
    check(10, True)
    check(4, False)
    check(MAX_N, brute(MAX_N))
    check(1_999_999_999, brute(1_999_999_999))
    check(1_000_000_000, True)


def test_square_sum():
    random.seed(1)
    for _ in range(3000):
        n = random.randint(1, MAX_N)
        assert square_sum(n) == digits_sum(n)


def test_problem_card_chains():
    assert chain(23) == ([23, 13, 10, 1], 1)
    assert chain(5) == ([5, 25, 29, 85, 89, 145, 42, 20, 4, 16, 37, 58], 89)


def test_walk_seven():
    assert chain(7) == ([7, 49, 97, 130, 10, 1], 1)
    assert trace(7) == [(49, 97), (97, 10), (130, 1), (10, 1), (1, 1)]


def test_walk_five():
    assert trace(5) == [(25, 29), (29, 89), (85, 42), (89, 4), (145, 37), (42, 89), (20, 42), (4, 4)]


def test_cost_card_counts():
    # the set way takes one digit sum per stored number, two pointers take three per step
    assert len(chain(5)[0]) == 12
    assert len(trace(5)) * 3 == 24


def test_rules_bounds():
    # the largest digit square sum of any number up to the limit: try every leading part
    s = str(MAX_N)
    best = digits_sum(MAX_N)
    for i, c in enumerate(s):
        for d in range(int(c)):
            best = max(best, digits_sum(int(s[:i] or "0")) + d * d + 81 * (len(s) - i - 1))
    assert best == 730 == digits_sum(1_999_999_999)
    assert max(digits_sum(n) for n in range(1, 1000)) == 243


def test_chains_stay_short():
    # any start takes one step into 1..730, and no chain from there holds more than 19 numbers
    assert max(len(chain(n)[0]) for n in range(1, 731)) == 19


def test_only_one_loop_without_one():
    for n in range(1, 731):
        seen, again = chain(n)
        loop = seen[seen.index(again):]
        assert loop == [1] or sorted(loop) == sorted(LOOP)
    assert [square_sum(a) for a in LOOP] == LOOP[1:] + LOOP[:1]
    assert square_sum(1) == 1


def test_repeat_until_one_never_ends_for_five():
    n = 5
    for _ in range(100_000):
        n = square_sum(n)
        assert n != 1


def compare_before_moving(n):
    slow = fast = n
    while slow != fast:
        slow = square_sum(slow)
        fast = square_sum(square_sum(fast))
    return slow == 1


def test_watch_out_bug():
    assert compare_before_moving(7) is False
    assert all(compare_before_moving(n) is False for n in range(2, 500))


def test_random_against_brute_force():
    random.seed(202)
    for k in range(4000):
        n = random.randint(1, 2000) if k % 2 else random.randint(1, MAX_N)
        check(n, brute(n))


def test_every_small_start():
    for n in range(1, 3000):
        check(n, brute(n))
