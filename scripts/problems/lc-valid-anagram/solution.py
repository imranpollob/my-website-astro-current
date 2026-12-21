"""Valid Anagram (LeetCode 242): every rung as its own function."""
from collections import Counter


def is_anagram_crossoff(s, t):
    """The obvious way: for each letter of s, hunt through t for an unused copy and cross it off."""
    if len(s) != len(t):
        return False
    used = [False] * len(t)
    for ch in s:
        for j in range(len(t)):
            if not used[j] and t[j] == ch:
                used[j] = True
                break
        else:
            return False
    return True


def is_anagram_sorted(s, t):
    """Sort both words and compare."""
    return sorted(s) == sorted(t)


def is_anagram(s, t):
    if len(s) != len(t):
        return False
    counts = [0] * 26
    for ch in s:
        counts[ord(ch) - ord("a")] += 1
    for ch in t:
        counts[ord(ch) - ord("a")] -= 1
    return all(c == 0 for c in counts)


def is_anagram_counter(s, t):
    """Any characters, not only a to z: a hash map takes the place of the 26 slots."""
    return Counter(s) == Counter(t)


def is_anagram_same_letters(s, t):
    """The bug: only check which letters appear, not how many times."""
    return set(s) == set(t) and len(s) == len(t)


def trace_crossoff(s, t):
    """One event per letter of s: (position in s, position found in t or None, looks taken)."""
    used = [False] * len(t)
    events = []
    for i, ch in enumerate(s):
        looks = 0
        found = None
        for j in range(len(t)):
            looks += 1
            if not used[j] and t[j] == ch:
                used[j] = True
                found = j
                break
        events.append((i, found, looks))
        if found is None:
            return events, False
    return events, True


def trace_counts(s, t):
    """Counts after each step: first s counts up, then t counts down. Returns (events, answer).
    An event is (phase, position, letter, counts as a dict of the non-zero slots)."""
    counts = {}
    events = []
    for i, ch in enumerate(s):
        counts[ch] = counts.get(ch, 0) + 1
        events.append(("up", i, ch, {k: v for k, v in counts.items() if v}))
    for i, ch in enumerate(t):
        counts[ch] = counts.get(ch, 0) - 1
        events.append(("down", i, ch, {k: v for k, v in counts.items() if v}))
    return events, all(v == 0 for v in counts.values())
