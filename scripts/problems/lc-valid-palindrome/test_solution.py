import random
import string

from solution import is_palindrome, is_palindrome_copy, trace

RUNGS = [is_palindrome_copy, is_palindrome]
ALNUM = string.ascii_letters + string.digits
NOISE = " ,.!?:;'-_@#"
PRINTABLE = [chr(c) for c in range(32, 127)]


def brute(s):
    # straight from the statement: lowercase, drop non-alphanumeric, read both ways
    kept = [c.lower() for c in s if c in ALNUM]
    return all(kept[i] == kept[len(kept) - 1 - i] for i in range(len(kept)))


def check(s, want):
    assert brute(s) == want
    for f in RUNGS:
        assert f(s) == want, (f.__name__, s)


def test_official_examples():
    check("A man, a plan, a canal: Panama", True)
    check("race a car", False)
    check(" ", True)


def test_our_examples():
    check("Top, spot!", True)
    check("Top, pit!", False)
    check("Noon", True)


def test_edge_cases():
    check(", .", True)          # only punctuation: empty after cleaning
    check("?!", True)
    check("a", True)
    check("7", True)
    check("1a2", False)         # digits are kept
    check("1a1", True)
    check("0P", False)          # digit against letter
    check("Aa", True)           # mixed case
    check("ab", False)
    check("a.", True)
    check(".a", True)


def test_letters_only_bug():
    # checking only letters would call "1a2" a palindrome; the right answer is false
    letters_only = "".join(c.lower() for c in "1a2" if c.isalpha())
    assert letters_only == letters_only[::-1]
    assert is_palindrome("1a2") is False


def test_walk_trace():
    events, ok = trace("Top, spot!")
    assert ok
    assert events == [
        ("skip-right", 0, 9),
        ("match", 0, 8),
        ("match", 1, 7),
        ("match", 2, 6),
        ("skip-left", 3, 5),
        ("skip-left", 4, 5),
        ("meet", 5, 5),
    ]


def test_mismatch_trace():
    events, ok = trace("Top, pit!")
    assert not ok
    assert events == [("skip-right", 0, 8), ("match", 0, 7), ("mismatch", 1, 6)]


def test_trace_agrees():
    rng = random.Random(3)
    for _ in range(2000):
        s = "".join(rng.choice(PRINTABLE) for _ in range(rng.randint(1, 12)))
        assert trace(s)[1] == is_palindrome(s)


def make_palindrome(rng):
    core = [rng.choice(ALNUM) for _ in range(rng.randint(0, 8))]
    mirror = core + ([rng.choice(ALNUM)] if rng.random() < 0.5 else []) + core[::-1]
    out = []
    for c in mirror:
        while rng.random() < 0.3:
            out.append(rng.choice(NOISE))
        out.append(c.swapcase() if c.isalpha() and rng.random() < 0.5 else c)
    while rng.random() < 0.3:
        out.append(rng.choice(NOISE))
    return "".join(out) or rng.choice(NOISE)


def test_random_against_brute():
    rng = random.Random(1)
    trues = 0
    for k in range(4000):
        if k % 2:
            s = make_palindrome(rng)
            if rng.random() < 0.5:  # break it at one position, sometimes
                i = rng.randrange(len(s))
                s = s[:i] + rng.choice(PRINTABLE) + s[i + 1:]
        else:
            s = "".join(rng.choice(PRINTABLE) for _ in range(rng.randint(1, 14)))
        want = brute(s)
        trues += want
        for f in RUNGS:
            assert f(s) == want, (f.__name__, s)
    assert 1000 < trues < 3000  # both answers are well exercised


def test_long_input():
    half = "ab1" * 33_333
    s = half + "X" + half[::-1].upper()
    assert len(s) == 199_999
    assert is_palindrome(s) and is_palindrome_copy(s)
