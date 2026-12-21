import itertools
import random
import sys

import pytest

from solution import (all_subsequences, is_subsequence, lcs_brute, lcs_memo, lcs_plain, lcs_rows,
                      longest_common_subsequence, memo_order, mismatch_calls, plain_calls, table)

RUNGS = [lcs_brute, lcs_plain, lcs_memo, longest_common_subsequence, lcs_rows]
FAST = [lcs_memo, longest_common_subsequence, lcs_rows]


def brute(a, b):
    """Independent check: every choice of positions in a, tested against b with find()."""
    best = 0
    for k in range(len(a) + 1):
        for pos in itertools.combinations(range(len(a)), k):
            at = -1
            for p in pos:
                at = b.find(a[p], at + 1)
                if at < 0:
                    break
            else:
                best = max(best, k)
    return best


# ---------- official examples ----------
@pytest.mark.parametrize("a, b, want", [("abcde", "ace", 3), ("abc", "abc", 3), ("abc", "def", 0)])
def test_official(a, b, want):
    for f in RUNGS:
        assert f(a, b) == want, f.__name__


# ---------- our examples ----------
def test_main_example():
    for f in RUNGS:
        assert f("ruble", "bluer") == 3, f.__name__
    assert brute("ruble", "bluer") == 3


def test_problem_cards():
    # subsequence card: from "ruble", r b e is a subsequence but b u r is not
    assert is_subsequence("rbe", "ruble") and not is_subsequence("bur", "ruble")
    # common card: ble is in both words; ru is in ruble but not in bluer
    assert is_subsequence("ble", "ruble") and is_subsequence("ble", "bluer")
    assert is_subsequence("ru", "ruble") and not is_subsequence("ru", "bluer")
    assert is_subsequence("ur", "bluer") and not is_subsequence("ur", "ruble")
    # ble is the only common subsequence of length three
    common3 = {s for s in all_subsequences("ruble") if len(s) == 3 and is_subsequence(s, "bluer")}
    assert common3 == {"ble"}
    # no common letters, and one word inside the other
    for f in RUNGS:
        assert f("ruble", "xyz") == 0
        assert f("ble", "ruble") == 3
        assert f("ruble", "ruble") == 5


def test_think_cards():
    # both end in e: ruble and blue share b, l, e. Without the e, rubl and blu share b, l.
    assert longest_common_subsequence("ruble", "blue") == 3
    assert longest_common_subsequence("rubl", "blu") == 2
    # last letters differ (e and r): drop the e of ruble, or the r of bluer
    assert longest_common_subsequence("rubl", "bluer") == 2
    assert longest_common_subsequence("ruble", "blue") == 3
    assert longest_common_subsequence("ruble", "bluer") == max(2, 3)


def test_brute_card():
    subs = all_subsequences("ruble")
    assert len(subs) == 32 and subs[0] == "" and len(set(subs)) == 32
    ok = [s for s in subs if is_subsequence(s, "bluer")]
    assert max(ok, key=len) == "ble"
    assert "r" in ok and "ru" not in ok and "rble" not in ok and "uble" not in ok and "ruble" not in ok
    assert 2**20 == 1_048_576 and len(str(2**1000)) == 302


# ---------- the traces the walks show ----------
def test_table_walk_trace():
    dp = table("ruble", "bluer")
    assert dp == [
        [0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 1],
        [0, 0, 0, 1, 1, 1],
        [0, 1, 1, 1, 1, 1],
        [0, 1, 2, 2, 2, 2],
        [0, 1, 2, 2, 3, 3],
    ]
    # five matches, one per row: r-r, u-u, b-b, l-l, e-e, at these columns
    matches = [(i, j) for i in range(1, 6) for j in range(1, 6) if "ruble"[i - 1] == "bluer"[j - 1]]
    assert matches == [(1, 5), (2, 3), (3, 1), (4, 2), (5, 4)]
    # each match cell is its diagonal plus one
    for i, j in matches:
        assert dp[i][j] == dp[i - 1][j - 1] + 1
    # every other cell is the larger of above and left
    for i in range(1, 6):
        for j in range(1, 6):
            if (i, j) not in matches:
                assert dp[i][j] == max(dp[i - 1][j], dp[i][j - 1])
    # the values the walk narrates
    assert (dp[1][5], dp[2][3], dp[3][1], dp[4][2], dp[5][4]) == (1, 1, 1, 2, 3)
    assert (dp[0][2], dp[2][2], dp[3][0], dp[4][1]) == (0, 0, 0, 1)


def test_neighbour_card_examples():
    dp = table("ruble", "bluer")
    # match cell: e with e is cell (5, 4): diagonal (4, 3) is 2, up (4, 4) is 2, left (5, 3) is 2, so 3
    assert ("ruble"[4], "bluer"[3]) == ("e", "e")
    assert (dp[4][3], dp[4][4], dp[5][3], dp[5][4]) == (2, 2, 2, 3)
    # mismatch cell: e with r is cell (5, 5): up (4, 5) is 2, left (5, 4) is 3, so 3
    assert ("ruble"[4], "bluer"[4]) == ("e", "r")
    assert (dp[4][5], dp[5][4], dp[5][5]) == (2, 3, 3)


def test_plain_call_counts():
    count = plain_calls("ruble", "bluer")
    assert sum(map(sum, count)) == 150
    assert count[5][5] == 1 and count[4][5] == 1 and count[5][4] == 1
    # the repeat on the cost card: (4, 3) is rubl and blu, asked by (5, 4) and by (4, 4)
    assert count[4][3] == 2 and count[4][4] == 1 and count[3][4] == 2
    # the tree drawn on the card: (5,5) -> (4,5), (5,4); (4,5) -> (3,5), (4,4); (5,4) -> (4,3); (4,4) -> (3,4), (4,3)
    assert "ruble"[4] != "bluer"[4] and "ruble"[3] != "bluer"[4] and "ruble"[4] == "bluer"[3] and "ruble"[3] != "bluer"[3]


def test_memo_order():
    order, calls, memo = memo_order("ruble", "bluer")
    assert calls == 38 and len(order) == 21 and len(set(order)) == 21
    assert order[-1] == (5, 5)
    dp = table("ruble", "bluer")
    assert all(memo[k] == dp[k[0]][k[1]] for k in memo)
    missing = sorted({(i, j) for i in range(1, 6) for j in range(1, 6)} - set(order))
    assert missing == [(4, 1), (5, 1), (5, 2), (5, 3)]


def test_worst_case_numbers():
    assert len(str(mismatch_calls(1000, 1000))) == 601
    assert mismatch_calls(1, 1) == 3
    assert 1000 * 1000 == 1_000_000


# ---------- recursion depth ----------
def test_memo_too_deep_at_default_limit():
    assert sys.getrecursionlimit() == 1000
    with pytest.raises(RecursionError):
        lcs_memo("a" * 1000, "b" * 1000)
    assert longest_common_subsequence("a" * 1000, "b" * 1000) == 0


def test_memo_works_with_raised_limit():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    try:
        assert lcs_memo("a" * 1000, "b" * 1000) == 0
    finally:
        sys.setrecursionlimit(old)


# ---------- limits and edge cases ----------
def test_limits():
    a = "ab" * 500
    b = "ba" * 500
    assert longest_common_subsequence(a, a) == 1000
    assert longest_common_subsequence(a, b) == lcs_rows(a, b) == 999
    assert longest_common_subsequence("z" * 1000, "a" * 999 + "z") == 1


def test_single_letters():
    for f in RUNGS:
        assert f("a", "a") == 1
        assert f("a", "b") == 0
        assert f("a", "bca") == 1


def test_repeated_letters():
    for f in RUNGS:
        assert f("aaaa", "aa") == 2
        assert f("abab", "baba") == 3


def test_matching_last_letter_is_safe():
    # the "why it works" card: appending a shared last letter always adds exactly one
    rng = random.Random(5)
    for _ in range(500):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 7)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 7)))
        ch = rng.choice("abc")
        assert longest_common_subsequence(a + ch, b + ch) == longest_common_subsequence(a, b) + 1


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(1143)
    zero = 0
    for _ in range(1500):
        alphabet = "abcdefghij"[: rng.randint(1, 6)]
        a = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 9)))
        b = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 9)))
        want = brute(a, b)
        for f in RUNGS:
            assert f(a, b) == want, (f.__name__, a, b)
        zero += want == 0
    assert zero > 20


def test_random_fast_rungs_larger():
    rng = random.Random(7)
    for _ in range(300):
        alphabet = "abcdefghijklmnopqrstuvwxyz"[: rng.randint(1, 26)]
        a = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 60)))
        b = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 60)))
        want = longest_common_subsequence(a, b)
        assert lcs_memo(a, b) == lcs_plain(a, b) if len(a) + len(b) < 20 else lcs_memo(a, b) == want
        assert lcs_rows(a, b) == want
        assert lcs_rows(b, a) == want  # symmetric
