import random
from collections import Counter
from functools import lru_cache

import pytest

from solution import (first_ready_schedule, heap_trace, least_interval,
                      least_interval_every_choice, least_interval_heap)

RUNGS = [least_interval_every_choice, least_interval_heap, least_interval,
         lambda tasks, n: len(heap_trace(tasks, n))]


def oracle(tasks, n):
    """Exhaustive search that may also sit idle while a task is ready."""
    letters = sorted(set(tasks))
    start = tuple(tasks.count(t) for t in letters)

    @lru_cache(maxsize=None)
    def best(left, wait):
        if not any(left):
            return 0
        rest = tuple(max(w - 1, 0) for w in wait)
        options = [1 + best(left[:i] + (left[i] - 1,) + left[i + 1:], rest[:i] + (n,) + rest[i + 1:])
                   for i in range(len(left)) if left[i] and not wait[i]]
        if any(wait):
            options.append(1 + best(left, rest))
        return min(options)

    return best(start, (0,) * len(start))


def check_schedule(schedule, tasks, n):
    assert Counter(t for t in schedule if t) == Counter(tasks)
    last = {}
    for i, t in enumerate(schedule):
        if t:
            assert t not in last or i - last[t] > n, (schedule, t)
            last[t] = i
    assert schedule[-1] is not None


def text(schedule):
    return "".join(t or "_" for t in schedule)


@pytest.mark.parametrize("tasks,n,want", [
    # official examples
    ("AAABBB", 2, 8), ("ACABDB", 1, 6), ("AAABBB", 3, 10),
    # the short's examples
    ("PPPQ", 2, 7), ("SSTT", 2, 5), ("KKKKBBCCD", 2, 10),
    ("KKKKBBBBC", 2, 11), ("KKBBCCD", 1, 7), ("KKKBBCCD", 1, 8),
    # edges
    ("Z", 0, 1), ("Z", 100, 1), ("ZZ", 100, 102), ("AAABBB", 0, 6),
])
def test_fixed(tasks, n, want):
    assert oracle(list(tasks), n) == want
    for rung in RUNGS:
        assert rung(list(tasks), n) == want


def test_the_two_orders_on_the_order_card():
    check_schedule(["S", None, None, "S", "T", None, None, "T"], "SSTT", 2)
    check_schedule(["S", "T", None, "S", "T"], "SSTT", 2)


def test_traces_the_short_shows():
    tasks = "KKKKBBCCD"
    wrong = first_ready_schedule(tasks, 2)
    check_schedule(wrong, tasks, 2)
    assert text(wrong) == "BCDBCK__K__K__K"
    trace = heap_trace(tasks, 2)
    assert text(r["ran"] for r in trace) == "KBCKBCKD_K"
    check_schedule([r["ran"] for r in trace], tasks, 2)
    stats = {"calls": 0, "states": set()}
    assert least_interval_every_choice(tasks, 2, stats) == 10
    assert stats["calls"] == 805 and len(stats["states"]) == 194
    assert text(r["ran"] for r in heap_trace("PPPQ", 2)) == "PQ_P__P"


def test_biggest_input():
    tasks = ["Z"] * 10_000
    assert least_interval(tasks, 100) == 1_009_900
    assert least_interval_heap(tasks, 100) == 1_009_900


def test_random_against_the_oracle():
    rng = random.Random(621)
    for _ in range(3000):
        letters = "ABCDE"[: rng.randint(1, 5)]
        tasks = [rng.choice(letters) for _ in range(rng.randint(1, 8))]
        n = rng.randint(0, 4)
        want = oracle(tasks, n)
        for rung in RUNGS:
            assert rung(tasks, n) == want, (tasks, n)
        schedule = [r["ran"] for r in heap_trace(tasks, n)]
        check_schedule(schedule, tasks, n)
        wrong = first_ready_schedule(tasks, n)
        check_schedule(wrong, tasks, n)
        assert len(wrong) >= want


def test_random_bigger_rungs_agree():
    rng = random.Random(75)
    for _ in range(2000):
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[: rng.randint(1, 26)]
        tasks = [rng.choice(letters) for _ in range(rng.randint(1, 300))]
        n = rng.randint(0, 100)
        want = least_interval(tasks, n)
        assert least_interval_heap(tasks, n) == want
        check_schedule([r["ran"] for r in heap_trace(tasks, n)], tasks, n)
