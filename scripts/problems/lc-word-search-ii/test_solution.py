import copy
import itertools
import random
import string

import pytest

from solution import (RUNGS, brute, build, cells, count_paths, exist, find_words, find_words_each,
                      find_words_no_clear, find_words_trie, grid, prefixes, steps_each, steps_trie,
                      trace_each, trace_trie)


def run(f, board, words):
    b = copy.deepcopy(board)
    out = f(b, list(words))
    assert b == board, "the board must be unchanged"
    assert len(out) == len(set(out)), "each word is listed once"
    return set(out)


# ---------- the official examples ----------
OFFICIAL_1 = grid(["oaan", "etae", "ihkr", "iflv"])


@pytest.mark.parametrize("f", RUNGS)
def test_official(f):
    assert run(f, OFFICIAL_1, ["oath", "pea", "eat", "rain"]) == {"eat", "oath"}
    assert run(f, grid(["ab", "cd"]), ["abcb"]) == set()


# ---------- our example (cover, the problem, the walks) ----------
BOARD = grid(["rope", "ktns", "anet"])
WORDS = ["rope", "rose", "rot", "net"]


@pytest.mark.parametrize("f", RUNGS)
def test_our_example(f):
    assert run(f, BOARD, WORDS) == {"rope", "rot", "net"}


def test_our_example_order():
    # reading order of the start cells decides the order found
    assert find_words(copy.deepcopy(BOARD), WORDS) == ["rope", "rot", "net"]
    assert find_words_trie(copy.deepcopy(BOARD), WORDS) == ["rope", "rot", "net"]


def test_rose_fails_no_s_next_to_o():
    letters = cells(BOARD)
    o = (0, 1)
    around = {letters.get((o[0] + dr, o[1] + dc)) for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1))}
    assert "s" not in around and around - {None} == {"r", "p", "t"}


def test_net_two_ways_and_the_bug():
    assert find_words_no_clear(copy.deepcopy(BOARD), WORDS) == ["rope", "rot", "net", "net"]


SMALL = grid(["po", "st"])


@pytest.mark.parametrize("f", RUNGS)
def test_small_rules(f):
    # stop goes round the square; post needs a corner step; pop needs the p twice
    assert run(f, SMALL, ["stop", "post", "pop"]) == {"stop"}


# ---------- edge cases ----------
@pytest.mark.parametrize("f", RUNGS)
def test_edges(f):
    assert run(f, [["a"]], ["a"]) == {"a"}
    assert run(f, [["a"]], ["b", "aa"]) == set()
    assert run(f, grid(["ab"]), ["ab", "ba", "aba"]) == {"ab", "ba"}
    # a word that is the start of a longer word: the walk must continue past it
    assert run(f, grid(["abc"]), ["ab", "abc", "abcd"]) == {"ab", "abc"}
    # the longer word first in the list
    assert run(f, grid(["abc"]), ["abc", "ab"]) == {"ab", "abc"}
    # a palindrome traced from both ends is listed once
    assert run(f, grid(["tot"]), ["tot"]) == {"tot"}
    # a 12 by 12 grid and a ten letter word
    big = [["a"] * 12 for _ in range(12)]
    big[11][11] = "b"
    assert run(f, big, ["a" * 9 + "b", "b" + "a" * 9, "ab", "bb"]) == {"a" * 9 + "b", "b" + "a" * 9, "ab"}


def test_trie_build():
    root = build(WORDS)
    assert prefixes(root) == ["", "n", "ne", "net", "r", "ro", "rop", "rope", "ros", "rose", "rot"]


# ---------- the exact traces the walks show ----------
def test_rung1_trace_rose_rope():
    ev, ok = trace_each(BOARD, "rose")
    assert not ok
    enters = [(e[1]) for e in ev if e[0] == "enter"]
    assert enters == [(0, 0), (0, 1)]
    misses_from_o = [e[1] for e in ev if e[0] == "miss" and e[2] == 2]
    assert misses_from_o == [(0, 2), (1, 1)]          # p and t; r is on the path
    ev, ok = trace_each(BOARD, "rope")
    assert ok and [e[1] for e in ev if e[0] == "enter"] == [(0, 0), (0, 1), (0, 2), (0, 3)]
    ev, ok = trace_each(BOARD, "rot")
    assert ok and [e[1] for e in ev if e[0] == "enter"] == [(0, 0), (0, 1), (1, 1)]


def test_trie_walk_from_r():
    ev, found = trace_trie(BOARD, WORDS, trim=False)
    assert found == ["rope", "rot", "net"]
    first = ev[:ev.index(("back", (0, 0), "r")) + 1]
    assert [(k, c, s) for k, c, s in first if k in ("enter", "found", "back")] == [
        ("enter", (0, 0), "r"), ("enter", (0, 1), "ro"), ("enter", (0, 2), "rop"), ("enter", (0, 3), "rope"),
        ("found", (0, 3), "rope"), ("back", (0, 3), "rope"), ("back", (0, 2), "rop"),
        ("enter", (1, 1), "rot"), ("found", (1, 1), "rot"), ("back", (1, 1), "rot"), ("back", (0, 1), "ro"),
        ("back", (0, 0), "r")]


def test_trie_walk_other_starts():
    ev, found = trace_trie(BOARD, WORDS, trim=False)
    rest = ev[ev.index(("back", (0, 0), "r")) + 1:]
    starts_missed = [c for k, c, s in rest if k == "miss" and len(s) == 1]
    assert starts_missed == [(0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 3), (2, 0), (2, 2), (2, 3)]
    enters = [(c, s) for k, c, s in rest if k == "enter"]
    assert enters == [((1, 2), "n"), ((2, 2), "ne"), ((2, 3), "net"),
                      ((2, 1), "n"), ((2, 2), "ne"), ((2, 3), "net")]
    assert [s for k, c, s in rest if k == "found"] == ["net"]
    assert steps_trie(BOARD, WORDS, trim=False) == 11


def test_trim_trace():
    ev, found = trace_trie(BOARD, WORDS, trim=True)
    assert found == ["rope", "rot", "net"]
    assert [s for k, c, s in ev if k == "trim"] == ["rope", "rop", "rot", "net", "ne", "n"]
    # after the trim, the second n stops after one check
    i = ev.index(("trim", (1, 2), "n"))
    assert ("miss", (2, 1), "n") in ev[i:]
    assert steps_trie(BOARD, WORDS, trim=True) == 8


def test_rung1_steps_example():
    assert [steps_each(BOARD, [w]) for w in WORDS] == [4, 2, 3, 3]


# ---------- the costs on the cards ----------
def test_path_counts_small():
    # count_paths against a direct enumeration on small grids
    for rows, cols, k in [(1, 1, 3), (2, 2, 4), (2, 3, 6), (3, 3, 5)]:
        direct = [0] * k

        def go(r, c, seen):
            direct[len(seen) - 1] += 1
            if len(seen) == k:
                return
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen:
                    go(nr, nc, seen | {(nr, nc)})

        for r in range(rows):
            for c in range(cols):
                go(r, c, {(r, c)})
        assert count_paths(rows, cols, k) == direct


def test_cost_formula_matches_counters_small():
    """On an all-a grid, a word of k a's then another letter makes exactly one step per path of 1..k cells,
    alone (rung 1), and all such words together make that many steps once (the trie walk)."""
    for rows, cols, k in [(3, 3, 3), (3, 4, 4), (4, 4, 3)]:
        board = [["a"] * cols for _ in range(rows)]
        per_word = sum(count_paths(rows, cols, k))
        words = ["a" * k + x + y for x in "bcd" for y in "xyz"]
        assert steps_each(board, words) == len(words) * per_word
        assert steps_trie(board, words, trim=False) == per_word
        assert steps_trie(board, words, trim=True) == per_word
        assert find_words(copy.deepcopy(board), words) == []


def test_trim_formula_small():
    for rows, cols, k in [(3, 3, 4), (3, 4, 5)]:
        board = [["a"] * cols for _ in range(rows)]
        assert steps_trie(board, ["a" * k], trim=False) == sum(count_paths(rows, cols, k))
        assert steps_trie(board, ["a" * k], trim=True) == k


PATHS_12 = [144, 528, 1448, 4040, 10352, 27312, 69232, 178864, 449200, 1142544]


def test_cost_numbers_12():
    assert count_paths(12, 12, 10) == PATHS_12
    per_word = sum(PATHS_12[:6])                 # paths of one to six cells, all a's
    assert per_word == 43_824
    assert 25 * 26 ** 3 >= 30_000                # enough different words: six a's, a non-a letter, three letters
    assert 30_000 * per_word == 1_314_720_000
    assert sum(PATHS_12) == 1_883_664            # trimming demo: one word of ten a's, without trimming
    assert 30_000 * 10 == 300_000                # building the trie reads every letter once


# ---------- random cases against the brute force ----------
def random_case(rng):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    alpha = rng.choice(["ab", "abc", "abcd"])
    board = [[rng.choice(alpha) for _ in range(cols)] for _ in range(rows)]
    words = set()
    for _ in range(rng.randint(1, 12)):
        words.add("".join(rng.choice(alpha) for _ in range(rng.randint(1, 6))))
    return board, sorted(words, key=lambda _: rng.random())


def test_random_against_brute():
    rng = random.Random(212)
    hits = 0
    for _ in range(1500):
        board, words = random_case(rng)
        want = brute(board, words)
        hits += len(want)
        for f in RUNGS:
            assert run(f, board, words) == want, (board, words, f.__name__)
        assert set(find_words_no_clear(copy.deepcopy(board), words)) == want
        assert all(exist(board, w) == (w in want) for w in words)
        assert steps_trie(board, words, trim=True) <= steps_trie(board, words, trim=False)
    assert hits > 2000        # the cases do find words


def test_random_lowercase_bigger():
    rng = random.Random(7)
    for _ in range(40):
        rows, cols = rng.randint(3, 6), rng.randint(3, 6)
        board = [[rng.choice("etaoins") for _ in range(cols)] for _ in range(rows)]
        words = list({"".join(rng.choice("etaoins") for _ in range(rng.randint(1, 5))) for _ in range(60)})
        want = brute(board, words)
        for f in RUNGS:
            assert run(f, board, words) == want
