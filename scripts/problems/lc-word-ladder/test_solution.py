import random
import sys

import pytest

sys.dont_write_bytecode = True
from solution import (END, START, WORDS, all_ladders, both_ends, both_ends_trace, bucket_steps, compare_steps,  # noqa: E402
                      compare_with_all, count_ladders, file_words, full_list, grid_words, ladder_length, made_up_list,
                      one_apart, patterns, try_every_ladder, walk_trace, words_reached)

RUNGS = [try_every_ladder, compare_with_all, ladder_length, both_ends]
FAST = RUNGS[1:]

# ---------- the official LeetCode examples ----------
OFFICIAL = [
    ("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"], 5),
    ("hit", "cog", ["hot", "dot", "dog", "lot", "log"], 0),
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("begin,end,words,expected", OFFICIAL)
def test_official(rung, begin, end, words, expected):
    assert rung(begin, end, list(words)) == expected


# ---------- our example ----------
@pytest.mark.parametrize("rung", RUNGS)
def test_our_example(rung):
    assert rung(START, END, WORDS) == 6                                        # counted in words, not changes
    assert rung(START, END, [w for w in WORDS if w != "bond"]) == 0            # no way through
    assert rung(START, END, [w for w in WORDS if w != "pond"]) == 0            # the end is not in the list
    assert rung(START, END, WORDS + [START]) == 6                              # the start may be in the list


def test_right_letters_get_stuck():
    assert all(a != b for a, b in zip(START, END))
    ladder = ["lake", "lane", "land", "band", "bond", "pond"]
    assert all(one_apart(a, b) for a, b in zip(ladder, ladder[1:])) and set(ladder[1:]) <= set(WORDS)
    assert "pand" not in WORDS and "lond" not in WORDS
    # from the start, swapping in only letters of the end never gets there
    reach, todo = {START}, [START]
    while todo:
        w = todo.pop()
        for i in range(4):
            n = w[:i] + END[i] + w[i + 1:]
            if n in WORDS and n not in reach:
                reach.add(n)
                todo.append(n)
    assert reach == {"lake", "lane", "land"}


# ---------- edge cases ----------
@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("begin,end,words,expected", [
    ("a", "c", ["a", "b", "c"], 2),              # one letter words are all one change apart
    ("a", "c", ["b"], 0),
    ("ab", "cd", ["cd"], 0),                     # two changes, nothing between
    ("ab", "cb", ["cb"], 2),                     # one change
    ("aa", "bb", ["ab", "bb", "aa"], 3),         # the start is in the list
])
def test_edges(rung, begin, end, words, expected):
    assert rung(begin, end, words) == expected


# ---------- random cases ----------
def random_case(rnd, letters, length, most):
    pool = sorted({"".join(rnd.choice(letters) for _ in range(length)) for _ in range(most * 3)})
    rnd.shuffle(pool)
    begin = "".join(rnd.choice(letters) for _ in range(length))
    end = begin
    while end == begin:
        end = "".join(rnd.choice(letters) for _ in range(length))
    words = pool[:rnd.randint(1, most)]
    if rnd.random() < 0.8 and end not in words:
        words.append(end)
    return begin, end, words


def test_random_against_every_ladder():
    rnd = random.Random(7)
    found = 0
    for _ in range(3000):
        case = random_case(rnd, "abc", rnd.randint(1, 4), 9)
        want = try_every_ladder(*case)
        found += want > 0
        for rung in FAST:
            assert rung(*case) == want, (rung.__name__, case)
    assert 500 < found < 2900


def test_random_bigger():
    rnd = random.Random(8)
    answers = set()
    for _ in range(300):
        case = random_case(rnd, "abcd", rnd.randint(3, 5), 120)
        got = {rung(*case) for rung in FAST}
        assert len(got) == 1, case
        answers |= got
    assert max(answers) >= 7 and 0 in answers


# ---------- the claims the cards make ----------
def test_every_ladder_card():
    ladders, lands = all_ladders(START, END, WORDS)
    assert [len(p) for p in ladders] == [6, 7, 7, 8, 6, 9, 7, 8, 9, 9, 10, 6, 9, 7]
    assert len(ladders) == 14 and count_ladders(START, END, WORDS) == 14
    assert dict(lands) == {"lake": 1, "lane": 5, "bake": 5, "bane": 5, "land": 8, "band": 8, "lend": 12, "bend": 12,
                           "bond": 14, "pond": 14}
    assert ["lake", "lane", "land", "lend", "bend", "band", "bond", "pond"] in ladders     # band as the sixth word
    assert ["lake", "lane", "land", "band", "bond", "pond"] in ladders                     # band as the fourth word


def test_growth():
    nine, sixteen = grid_words("abc"), grid_words("abcd")
    assert (len(nine), len(sixteen)) == (9, 16)
    assert len(all_ladders("aa", "cc", nine)[0]) == count_ladders("aa", "cc", nine) == 130
    assert count_ladders("aa", "dd", sixteen) == 948310


def test_walk_trace():
    trace, count = walk_trace(START, END, WORDS)
    assert [(w, n) for w, n, _ in trace] == [("lake", 1), ("bake", 2), ("lane", 2), ("bane", 3), ("land", 3), ("band", 4),
                                             ("lend", 4), ("bond", 5), ("bend", 5), ("pond", 6)]
    new = {w: [o for _, _, inside in looks for o, is_new in inside if is_new] for w, _, looks in trace}
    assert new == {"lake": ["bake", "lane"], "bake": ["bane"], "lane": ["land"], "bane": ["band"], "land": ["lend"],
                   "band": ["bond", "bend"], "lend": [], "bond": ["pond"], "bend": [], "pond": []}
    land = next(looks for w, _, looks in trace if w == "land")
    assert land == [("*and", "open", [("band", False), ("land", False)]), ("l*nd", "open", [("lend", True), ("land", False)]),
                    ("la*d", "open", [("land", False)]), ("lan*", "empty", [])]
    lane = next(looks for w, _, looks in trace if w == "lane")
    assert lane[3] == ("lan*", "open", [("lane", False), ("land", True)])        # lane emptied the last bucket


def test_buckets_card():
    assert patterns("land") == ["*and", "l*nd", "la*d", "lan*"]
    b = file_words(WORDS)
    assert [b[p] for p in patterns("land")] == [["band", "land"], ["lend", "land"], ["land"], ["lane", "land"]]
    assert sum(one_apart("land", w) for w in WORDS) == 3
    for x in [START] + WORDS:
        for y in [START] + WORDS:
            if x != y:
                assert bool(set(patterns(x)) & set(patterns(y))) == one_apart(x, y)


def test_both_ends_trace():
    answer, rounds = both_ends_trace(START, END, WORDS)
    assert answer == 6
    assert rounds == [(0, ["bake", "lane"], None), (1, ["bond"], None), (1, ["band", "bend"], None),
                      (0, ["bane", "land"], None), (0, [], ("bane", "band"))]


def test_bucket_cost_at_the_limit():
    begin, end, words = full_list()
    assert len(set(words)) == 5000 and {len(w) for w in words} == {10} and begin not in words and end in words
    filed, asked, read = bucket_steps(begin, end, words)
    assert filed == 50000 and 49000 < asked <= 50010 and 49000 < read <= 50000
    assert ladder_length(begin, end, words) == both_ends(begin, end, words) > 2


def test_compare_cost_at_the_limit():
    looks = compare_steps(*full_list())
    assert 24_900_000 < looks <= 25_000_000


def test_both_ends_cost():
    case = made_up_list()
    assert len(set(case[2])) == 5000
    assert ladder_length(*case) == both_ends(*case) == 6
    assert words_reached(*case) == (5001, 308)
