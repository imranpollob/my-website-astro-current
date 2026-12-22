"""Valid Parenthesis String: every rung, as its own function. Python 3.12."""

from itertools import product


def is_balanced(s):
    """The check for a string with no stars: count the brackets still open."""
    opens = 0
    for c in s:
        opens += 1 if c == "(" else -1
        if opens < 0:
            return False
    return opens == 0


def valid_by_every_reading(s):
    """Rung 1: try all three meanings of every star, then check each string."""
    for picks in product(["(", ")", ""], repeat=s.count("*")):
        if is_balanced(fill(s, picks)):
            return True
    return False


def fill(s, picks):
    """The string with its stars replaced, in order, by the picks."""
    left = iter(picks)
    return "".join(next(left) if c == "*" else c for c in s)


MOVES = {"(": [1], ")": [-1], "*": [-1, 0, 1]}


def valid_by_counts(s):
    """Rung 2: keep every open count that some reading allows."""
    counts = {0}
    for c in s:
        counts = {n + m for n in counts for m in MOVES[c] if n + m >= 0}
    return 0 in counts


def check_valid_string(s):
    """Rung 3: keep only the lowest and the highest open count."""
    low = high = 0
    for c in s:
        low += 1 if c == "(" else -1
        high += -1 if c == ")" else 1
        if high < 0:
            return False
        low = max(low, 0)
    return low == 0


def bug_no_lift(s):
    """The bug: low is never lifted back to zero."""
    low = high = 0
    for c in s:
        low += 1 if c == "(" else -1
        high += -1 if c == ")" else 1
        if high < 0:
            return False
    return low == 0


def bug_no_high_check(s):
    """The bug: it never stops when high drops below zero."""
    low = high = 0
    for c in s:
        low += 1 if c == "(" else -1
        high += -1 if c == ")" else 1
        low = max(low, 0)
    return low == 0


# ---------- traces the animations show ----------
def open_counts(s):
    """The open count after each character of a string with no stars."""
    opens, out = 0, []
    for c in s:
        opens += 1 if c == "(" else -1
        out.append(opens)
    return out


def all_readings(s):
    """Every reading, in the order rung 1 tries them: (picks, string, valid)."""
    out = []
    for picks in product(["(", ")", ""], repeat=s.count("*")):
        t = fill(s, picks)
        out.append((picks, t, is_balanced(t)))
    return out


def live_readings(s):
    """Open count of every reading of s that never went below zero, repeats kept."""
    counts = [0]
    for c in s:
        counts = [n + m for n in counts for m in MOVES[c] if n + m >= 0]
    return counts


def counts_trace(s):
    """The set rung 2 holds, before the first character and after each one."""
    counts = {0}
    out = [sorted(counts)]
    for c in s:
        counts = {n + m for n in counts for m in MOVES[c] if n + m >= 0}
        out.append(sorted(counts))
    return out


def range_trace(s):
    """For each character read: (char, raw low, high, low after the lift).

    The last entry has low after None when high dropped below zero.
    """
    low = high = 0
    out = []
    for c in s:
        low += 1 if c == "(" else -1
        high += -1 if c == ")" else 1
        if high < 0:
            out.append((c, low, high, None))
            return out
        out.append((c, low, high, max(low, 0)))
        low = max(low, 0)
    return out


def count_updates(s):
    """How many (count, meaning) pairs rung 2 works through on s."""
    return sum(len(before) * len(MOVES[c]) for before, c in zip(counts_trace(s), s))
