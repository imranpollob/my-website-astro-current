import random

from solution import (ListNode, add_by_converting, add_two_numbers, build, to_list, to_number, trace_add)

RUNGS = [add_by_converting, add_two_numbers]


def run(f, d1, d2):
    return to_list(f(build(d1), build(d2)))


def check(d1, d2, expected):
    for f in RUNGS:
        assert run(f, d1, d2) == expected, f.__name__


def digits(n):
    return [int(c) for c in reversed(str(n))]


def number(ds):
    return sum(d * 10 ** i for i, d in enumerate(ds))


def test_official_examples():
    check([2, 4, 3], [5, 6, 4], [7, 0, 8])
    check([0], [0], [0])
    check([9] * 7, [9] * 4, [8, 9, 9, 9, 0, 0, 0, 1])


def test_card_examples():
    check([6, 4, 2], [8, 7], [4, 2, 3])          # cover: 246 + 78 = 324
    check([3, 5], [1, 8], [4, 3, 1])             # the problem: 53 + 81 = 134
    check([2, 8, 9], [6, 5], [8, 3, 0, 1])       # obvious way and walk: 982 + 56 = 1038
    check([5], [5], [0, 1])                      # watch out: the last carry
    check([9, 9], [1], [0, 0, 1])                # 99 + 1 = 100
    check([7, 3], [5, 4], [2, 8])                # the key idea: 37 + 45 = 82


def test_walk_trace():
    assert trace_add([2, 8, 9], [6, 5]) == [
        (2, 6, 0, 8, 8, 0),
        (8, 5, 0, 13, 3, 1),
        (9, None, 1, 10, 0, 1),
        (None, None, 1, 1, 1, 0),
    ]


def test_dropping_the_last_carry_is_wrong():
    """The bug on the Watch out card: looping only while a list has a node."""
    l1, l2 = build([5]), build([5])
    dummy = tail = ListNode(0)
    carry = 0
    while l1 or l2:
        total = carry + (l1.val if l1 else 0) + (l2.val if l2 else 0)
        tail.next = ListNode(total % 10)
        tail = tail.next
        carry = total // 10
        l1, l2 = (l1.next if l1 else None), (l2.next if l2 else None)
    assert to_list(dummy.next) == [0]                    # the 1 is lost


def test_rules():
    assert 2 ** 63 - 1 == 9223372036854775807 and len(str(2 ** 63 - 1)) == 19
    biggest = [9] * 100
    check(biggest, biggest, digits(2 * (10 ** 100 - 1)))
    assert len(run(add_two_numbers, biggest, biggest)) == 101
    check([0], [7, 3], [7, 3])
    check([1], [9] * 100, [0] * 100 + [1])
    assert max(s[3] for s in trace_add(biggest, biggest)) == 19
    assert max(s[5] for s in trace_add(biggest, biggest)) == 1
    assert len(trace_add(biggest, biggest)) == 101


def test_inputs_are_not_changed():
    for f in RUNGS:
        a, b = build([2, 8, 9]), build([6, 5])
        f(a, b)
        assert to_list(a) == [2, 8, 9] and to_list(b) == [6, 5]
        assert to_number(a) == 982


def random_digits(rng):
    n = rng.choice([1, 2, 3, rng.randint(1, 100)])
    ds = [rng.choice([0, 9, rng.randint(0, 9)]) for _ in range(n)]
    if n > 1 and ds[-1] == 0:
        ds[-1] = rng.randint(1, 9)
    return ds


def test_random():
    rng = random.Random(2)
    for _ in range(3000):
        d1, d2 = random_digits(rng), random_digits(rng)
        expected = digits(number(d1) + number(d2))
        check(d1, d2, expected)
        steps = trace_add(d1, d2)
        assert [s[4] for s in steps] == expected
        assert all(s[5] in (0, 1) and s[3] <= 19 for s in steps)
