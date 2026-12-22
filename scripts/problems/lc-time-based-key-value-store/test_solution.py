import random

from solution import (
    TimeMap,
    TimeMapByKey,
    TimeMapDiary,
    TimeMapNoEmptyCheck,
    most_looks,
    run,
    trace_by_key,
    trace_diary,
    trace_search,
)

RUNGS = [TimeMapDiary, TimeMapByKey, TimeMap]

# the example every figure uses
LINES = [(2, "mia", "home"), (3, "leo", "school"), (5, "mia", "bus"), (7, "leo", "pool"), (9, "mia", "work"),
         (12, "mia", "lunch"), (14, "leo", "cafe"), (16, "mia", "gym"), (21, "mia", "park"), (27, "mia", "bed")]
MIA = [(t, v) for t, k, v in LINES if k == "mia"]
SETS = [("set", k, v, t) for t, k, v in LINES]


def oracle(calls):
    """Look back over every time, one tick at a time."""
    book, answers = {}, []
    for call in calls:
        if call[0] == "set":
            _, key, value, time = call
            book[key, time] = value
        else:
            _, key, time = call
            answers.append(next((book[key, t] for t in range(time, 0, -1) if (key, t) in book), ""))
    return answers


def test_official_example():
    calls = [("set", "foo", "bar", 1), ("get", "foo", 1), ("get", "foo", 3), ("set", "foo", "bar2", 4),
             ("get", "foo", 4), ("get", "foo", 5)]
    for cls in RUNGS:
        assert run(cls, calls) == ["bar", "bar", "bar2", "bar2"]


def test_first_cards():
    first = [("set", "mia", "home", 2), ("set", "mia", "bus", 5), ("set", "mia", "work", 9)]
    asks = [("get", "mia", t) for t in (7, 9, 11, 1)]
    for cls in RUNGS:
        assert run(cls, first + asks) == ["bus", "work", "work", ""]


def test_full_example_and_edges():
    asks = [("get", "mia", 18), ("get", "mia", 1), ("get", "mia", 30), ("get", "mia", 3), ("get", "mia", 8),
            ("get", "mia", 2), ("get", "mia", 5), ("get", "leo", 8), ("get", "leo", 2), ("get", "zoe", 30)]
    for cls in RUNGS:
        assert run(cls, SETS + asks) == ["gym", "", "bed", "home", "bus", "home", "bus", "pool", "", ""]
        assert cls().get("mia", 1) == ""
        assert run(cls, [("set", "a", "b", 10**7), ("get", "a", 10**7), ("get", "a", 10**7 - 1)]) == ["b", ""]


def test_get_does_not_create_keys():
    for cls in (TimeMapByKey, TimeMap):
        store = cls()
        store.get("nobody", 3)
        assert "nobody" not in store.saves


def test_diary_trace():
    kept = trace_diary(LINES, "mia", 18)
    assert kept == ["home", "home", "bus", "bus", "work", "lunch", "lunch", "gym", "gym", "gym"]


def test_by_key_trace():
    assert trace_by_key(MIA, 18) == [27, 21, 16]
    assert trace_by_key(MIA, 3) == [27, 21, 16, 12, 9, 5, 2]


def test_walk_traces():
    assert trace_search(MIA, 18) == ([(0, 3, 7, True), (4, 5, 7, False), (4, 4, 5, True)], 5)
    assert trace_search(MIA, 1) == ([(0, 3, 7, False), (0, 1, 3, False), (0, 0, 1, False)], 0)
    assert trace_search(MIA, 30) == ([(0, 3, 7, True), (4, 5, 7, True), (6, 6, 7, True)], 7)
    assert trace_search(MIA, 8)[1] == 2 and trace_search(MIA, 18)[1] == 5  # the split on "Why it works"


def test_watch_out_slip():
    assert run(TimeMapNoEmptyCheck, SETS + [("get", "mia", 1)]) == ["bed"]
    assert run(TimeMap, SETS + [("get", "mia", 1)]) == [""]
    try:
        TimeMapNoEmptyCheck().get("zoe", 1)
    except IndexError:
        pass
    else:
        raise AssertionError("expected a crash on an unknown key")


def test_most_looks():
    for n in list(range(1, 200)) + [4095, 4096, 100_000]:
        saves = [(t, "v") for t in range(1, n + 1)]
        worst = max(len(trace_search(saves, t)[0]) for t in (range(0, n + 2) if n < 200 else (0, 1, n // 2, n, n + 1)))
        assert worst == most_looks(n), n
    assert most_looks(100_000) == 17


def random_calls(rng):
    calls, time = [], 0
    for _ in range(rng.randint(1, 60)):
        key = rng.choice(["a", "b", "c"])
        if rng.random() < 0.55:
            time += rng.randint(1, 4)
            calls.append(("set", key, rng.choice(["x", "y", "z", "w"]) + str(rng.randint(0, 9)), time))
        else:
            calls.append(("get", key, rng.randint(1, time + 3)))
    return calls


def test_random_against_the_diary_and_oracle():
    rng = random.Random(981)
    gets = 0
    for _ in range(4000):
        calls = random_calls(rng)
        want = oracle(calls)
        gets += len(want)
        for cls in RUNGS:
            assert run(cls, calls) == want, (cls.__name__, calls)
    assert gets > 10_000
