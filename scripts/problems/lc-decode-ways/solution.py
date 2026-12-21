"""Decode Ways (LeetCode 91): every rung of the short, each a real solution.

A string of digits stands for letters: 1 is A, 2 is B, and so on up to 26 for Z.
Count the ways to cut the string into codes, where a code is 1 to 26 with no leading zero.
ways[i] is the number of ways to decode the first i digits, and ways[0] = 1 (nothing to decode).
"""


def decode_plain(s, n=None):
    n = len(s) if n is None else n
    if n == 0:
        return 1
    total = 0
    if s[n - 1] != "0":
        total += decode_plain(s, n - 1)
    if n > 1 and "10" <= s[n - 2:n] <= "26":
        total += decode_plain(s, n - 2)
    return total


def decode_memo(s, n=None, memo=None):
    n = len(s) if n is None else n
    memo = {} if memo is None else memo
    if n == 0:
        return 1
    if n not in memo:
        total = 0
        if s[n - 1] != "0":
            total += decode_memo(s, n - 1, memo)
        if n > 1 and "10" <= s[n - 2:n] <= "26":
            total += decode_memo(s, n - 2, memo)
        memo[n] = total
    return memo[n]


def decode_table(s):
    n = len(s)
    ways = [0] * (n + 1)
    ways[0] = 1
    for i in range(1, n + 1):
        if s[i - 1] != "0":
            ways[i] += ways[i - 1]
        if i > 1 and "10" <= s[i - 2:i] <= "26":
            ways[i] += ways[i - 2]
    return ways[n]


def num_decodings(s):
    if s[0] == "0":
        return 0
    prev, cur = 1, 1
    for i in range(1, len(s)):
        new = 0
        if s[i] != "0":
            new += cur
        if "10" <= s[i - 1:i + 1] <= "26":
            new += prev
        prev, cur = cur, new
    return cur


# ---------- helpers for the figures and tests (not shown on cards) ----------

def all_decodings(s):
    """Every way to cut s into valid codes, as lists of code strings, one-digit cut first."""
    if not s:
        return [[]]
    out = []
    if s[0] != "0":
        out += [[s[0]] + rest for rest in all_decodings(s[1:])]
    if len(s) > 1 and "10" <= s[:2] <= "26":
        out += [[s[:2]] + rest for rest in all_decodings(s[2:])]
    return out


def letters(code):
    return chr(ord("A") + int(code) - 1)


def table_trace(s):
    """ways[0..n] as the table rung fills it, and for each i the pair (one_ok, two_ok):
    whether the last digit alone is a code, and whether the last two digits are a code."""
    n = len(s)
    ways = [0] * (n + 1)
    ways[0] = 1
    gates = {}
    for i in range(1, n + 1):
        one_ok = s[i - 1] != "0"
        two_ok = i > 1 and "10" <= s[i - 2:i] <= "26"
        gates[i] = (one_ok, two_ok)
        if one_ok:
            ways[i] += ways[i - 1]
        if two_ok:
            ways[i] += ways[i - 2]
    return ways, gates


def two_trace(s):
    """(prev, cur) after each loop step of num_decodings, starting with (1, 1). Leading zero: empty."""
    if s[0] == "0":
        return []
    prev, cur = 1, 1
    steps = [(prev, cur)]
    for i in range(1, len(s)):
        new = 0
        if s[i] != "0":
            new += cur
        if "10" <= s[i - 1:i + 1] <= "26":
            new += prev
        prev, cur = cur, new
        steps.append((prev, cur))
    return steps


def plain_calls(s):
    """How many times decode_plain asks about each prefix length 0..len(s)."""
    count = [0] * (len(s) + 1)

    def go(n):
        count[n] += 1
        if n == 0:
            return 1
        total = 0
        if s[n - 1] != "0":
            total += go(n - 1)
        if n > 1 and "10" <= s[n - 2:n] <= "26":
            total += go(n - 2)
        return total

    go(len(s))
    return count


def plain_calls_ones(n):
    """Calls decode_plain makes on a string of n ones: calls(0) = 1, calls(1) = 2, calls(k) = 1 + calls(k-1) + calls(k-2)."""
    calls = [1, 2]
    for k in range(2, n + 1):
        calls.append(1 + calls[k - 1] + calls[k - 2])
    return calls[n]


def decode_bad_pair(s):
    """The watch-out bug: a pair counts when it is at most 26, so 06 counts as 6."""
    if s[0] == "0":
        return 0
    prev, cur = 1, 1
    for i in range(1, len(s)):
        new = 0
        if s[i] != "0":
            new += cur
        if int(s[i - 1:i + 1]) <= 26:
            new += prev
        prev, cur = cur, new
    return cur
