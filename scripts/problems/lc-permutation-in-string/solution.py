"""Permutation in String (LeetCode 567). Every rung is its own function.

The code cards show check_inclusion line for line.
"""
from collections import Counter

LETTERS = "abcdefghijklmnopqrstuvwxyz"


def check_by_sorting(s1, s2):
    """The obvious way: sort every stretch of len(s1) letters and compare."""
    m, want = len(s1), sorted(s1)
    for start in range(len(s2) - m + 1):
        if sorted(s2[start:start + m]) == want:
            return True
    return False


def check_by_counts(s1, s2):
    """Slide the window, keep 26 counts, and compare all 26 after every step."""
    m = len(s1)
    if m > len(s2):
        return False
    need, have = [0] * 26, [0] * 26
    for i in range(m):
        need[ord(s1[i]) - 97] += 1
        have[ord(s2[i]) - 97] += 1
    for right in range(m, len(s2)):
        if have == need:
            return True
        have[ord(s2[right]) - 97] += 1
        have[ord(s2[right - m]) - 97] -= 1
    return have == need


def check_inclusion(s1, s2):
    m = len(s1)
    if m > len(s2):
        return False
    bal = [0] * 26
    for i in range(m):
        bal[ord(s2[i]) - 97] += 1
        bal[ord(s1[i]) - 97] -= 1
    wrong = sum(x != 0 for x in bal)
    for right in range(m, len(s2)):
        if wrong == 0:
            return True
        new, old = s2[right], s2[right - m]
        for ch, step in (new, 1), (old, -1):
            i = ord(ch) - 97
            wrong -= bal[i] != 0
            bal[i] += step
            wrong += bal[i] != 0
    return wrong == 0


def check_plain_dict_bug(s1, s2):
    """The bug on the Watch out card: plain dicts keep letters whose count fell to zero."""
    m = len(s1)
    if m > len(s2):
        return False
    need, have = dict(Counter(s1)), {}
    for i in range(m):
        have[s2[i]] = have.get(s2[i], 0) + 1
    for right in range(m, len(s2)):
        if have == need:
            return True
        have[s2[right]] = have.get(s2[right], 0) + 1
        have[s2[right - m]] -= 1
    return have == need


# ---------- traces the animations show ----------
def stretches(s1, s2):
    """Every stretch of len(s1) letters in s2, left to right."""
    m = len(s1)
    return [s2[i:i + m] for i in range(len(s2) - m + 1)]


def balances(s1, window, letters):
    """For each letter: how many the window holds, minus how many s1 needs."""
    return [window.count(ch) - s1.count(ch) for ch in letters]


def trace(s1, s2, letters):
    """One entry per window position: (stretch, balances over `letters`, wrong), as check_inclusion sees them."""
    out = []
    for w in stretches(s1, s2):
        bal = balances(s1, w, letters)
        wrong = sum(b != 0 for b in balances(s1, w, LETTERS))
        out.append((w, bal, wrong))
    return out


# ---------- operation counts for the cost card ----------
def sort_cost(n, m):
    """Letters handed to sort by the obvious way, and roughly the steps: m log2 m for each stretch."""
    from math import log2
    k = n - m + 1
    return k * m, k * m * log2(m)


def counts_cost(n, m):
    """Count updates plus 26 comparisons for every window position."""
    return 2 * m + 2 * (n - m) + 26 * (n - m + 1)


def wrong_cost(n, m):
    """Score updates made by check_inclusion: two per letter to start, then two per step."""
    return 2 * m + 2 * (n - m)
