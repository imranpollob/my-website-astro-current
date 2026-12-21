import random
from functools import lru_cache

import pytest

from solution import (PAIRS, bug_counts, bug_no_empty_check, bug_no_final_check, cancel_cost, cancel_round,
                      is_valid, is_valid_cancel, trace)

RUNGS = [is_valid_cancel, is_valid]
OPEN = {"(": ")", "[": "]", "{": "}"}
CLOSE = set(OPEN.values())
ALL = "()[]{}"


@lru_cache(maxsize=None)
def brute(s):
    # straight from the statement: valid is empty, or an opener, a valid inside, its own closer, then a valid rest
    if s == "":
        return True
    if s[0] not in OPEN:
        return False
    for j in range(1, len(s), 2):
        if s[j] == OPEN[s[0]] and brute(s[1:j]) and brute(s[j + 1:]):
            return True
    return False


def check(s, want):
    assert brute(s) == want, s
    for f in RUNGS:
        assert f(s) == want, (f.__name__, s)


def test_official_examples():
    check("()", True)
    check("()[]{}", True)
    check("(]", False)
    check("([])", True)
    check("([)]", False)


def test_our_examples():
    check("{[()]}", True)
    check("{[(])}", False)
    check("{[()()]}", True)
    check("[{]}", False)
    check("{(])}", False)


def test_edge_cases():
    check("(", False)        # never closed
    check(")", False)        # closer with nothing open
    check("((", False)       # openers left over
    check("())", False)      # closer on an empty stack
    check(")(", False)       # closer first
    check("(()", False)
    check("[]]", False)
    check("{{}}", True)
    check("{}{}", True)
    check("((()))", True)


def test_strings_on_the_cards():
    # every string a figure shows, with the answer it shows
    for s, want in [("{[()]}", True), ("{[(])}", False), ("[}", False), ("{[}]", False), ("[[]", False),
                    ("{}}", False), ("}", False), ("[[", False), ("[{]}", False), ("{[()()]}", True)]:
        check(s, want)


def test_obvious_way_rounds():
    # the exact rounds the cancel card shows
    assert cancel_round("{[()()]}") == "{[]}"
    assert cancel_round("{[]}") == "{}"
    assert cancel_round("{}") == ""
    # a stuck string: nothing touches, so a round changes nothing
    assert cancel_round("[{]}") == "[{]}"
    assert cancel_round("(())") == "()"      # only the middle pair touches at the start


def test_cancel_cost_nested():
    n = 10_000
    s = "(" * (n // 2) + ")" * (n // 2)
    assert cancel_cost(s) == sum(n - 2 * k for k in range(n // 2)) == 25_005_000
    assert is_valid_cancel(s) and is_valid(s)


def test_stack_trace_valid():
    events, ok = trace("{[()()]}")
    assert ok
    assert events == [
        ("push", 0, [0], None),
        ("push", 1, [0, 1], None),
        ("push", 2, [0, 1, 2], None),
        ("pop", 3, [0, 1], 2),
        ("push", 4, [0, 1, 4], None),
        ("pop", 5, [0, 1], 4),
        ("pop", 6, [0], 1),
        ("pop", 7, [], 0),
    ]


def test_stack_trace_mismatch():
    events, ok = trace("[{]}")
    assert not ok
    assert events == [("push", 0, [0], None), ("push", 1, [0, 1], None), ("mismatch", 2, [0, 1], 1)]


def test_stack_trace_other_endings():
    assert trace("())") == ([("push", 0, [0], None), ("pop", 1, [], 0), ("empty", 2, [], None)], False)
    events, ok = trace("((")
    assert not ok and events[-1] == ("push", 1, [0, 1], None)   # ends with openers left over


def test_trace_agrees():
    rng = random.Random(3)
    for _ in range(3000):
        s = "".join(rng.choice(ALL) for _ in range(rng.randint(1, 10)))
        assert trace(s)[1] == is_valid(s)


def random_valid(rng, pairs):
    if pairs == 0:
        return ""
    k = rng.randint(0, pairs - 1)
    o = rng.choice("([{")
    return o + random_valid(rng, k) + OPEN[o] + random_valid(rng, pairs - 1 - k)


def test_random_against_brute():
    rng = random.Random(1)
    trues = 0
    for k in range(4000):
        if k % 2:
            s = random_valid(rng, rng.randint(1, 6))
            if rng.random() < 0.6:  # break it at one position, or swap two neighbours
                i = rng.randrange(len(s))
                if rng.random() < 0.5:
                    s = s[:i] + rng.choice(ALL) + s[i + 1:]
                elif i + 1 < len(s):
                    s = s[:i] + s[i + 1] + s[i] + s[i + 2:]
        else:
            s = "".join(rng.choice(ALL) for _ in range(rng.randint(1, 12)))
        want = brute(s)
        trues += want
        for f in RUNGS:
            assert f(s) == want, (f.__name__, s)
    assert 1000 < trues < 3000  # both answers are well exercised


def test_bugs():
    assert is_valid("[{]}") is False and bug_counts("[{]}") is True          # counting ignores order
    with pytest.raises(IndexError):
        bug_no_empty_check("}")                                            # the Watch out card's string
    with pytest.raises(IndexError):
        bug_no_empty_check(")")
    assert is_valid("[[") is False and bug_no_final_check("[[") is True    # leftovers missed
    assert is_valid("((") is False and bug_no_final_check("((") is True
    for s in ("{[()]}", "()[]{}", "(]"):                                   # the bugs agree where they should
        assert bug_no_final_check(s) == is_valid(s)


def test_long_input():
    s = "".join(random_valid(random.Random(5), 6) for _ in range(1500))
    assert len(s) >= 10_000 - 100 and is_valid(s) and is_valid_cancel(s)
    assert not is_valid(s + "(") and not is_valid_cancel(s + "(")
