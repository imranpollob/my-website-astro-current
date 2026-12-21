"""Group Anagrams (LeetCode 49): every rung as its own function.

Rungs: group_anagrams_compare (the obvious way), group_anagrams_sorted (the key idea: the letters in order are the tag),
group_anagrams (the better rung: the tag is the count of each of the 26 letters, no sorting; this is the code card).
"""
from collections import defaultdict


def group_anagrams_compare(strs):
    """The obvious way: compare each word with the first word of every group so far."""
    groups = []
    for word in strs:
        for group in groups:
            if sorted(word) == sorted(group[0]):
                group.append(word)
                break
        else:
            groups.append([word])
    return groups


def group_anagrams_sorted(strs):
    """Key idea: the word's letters in order is a tag that all its anagrams share."""
    groups = defaultdict(list)
    for word in strs:
        groups["".join(sorted(word))].append(word)
    return list(groups.values())


def group_anagrams(strs):
    groups = defaultdict(list)
    for word in strs:
        count = [0] * 26
        for ch in word:
            count[ord(ch) - ord("a")] += 1
        groups[tuple(count)].append(word)
    return list(groups.values())


def group_anagrams_list_key(strs):
    """The bug: a list is not hashable, so it cannot be a dict key (raises TypeError)."""
    groups = defaultdict(list)
    for word in strs:
        count = [0] * 26
        for ch in word:
            count[ord(ch) - ord("a")] += 1
        groups[count].append(word)
    return list(groups.values())


def trace_compare(strs):
    """One event per word: (word, [(first word of group, matched)], index of the group it joined or None)."""
    groups, events = [], []
    for word in strs:
        looked, joined = [], None
        for gi, group in enumerate(groups):
            ok = sorted(word) == sorted(group[0])
            looked.append((group[0], ok))
            if ok:
                group.append(word)
                joined = gi
                break
        if joined is None:
            groups.append([word])
        events.append((word, looked, joined))
    return events, groups


def trace_map(strs):
    """One event per word: (word, its tag, whether the tag was already in the map, the map after the step)."""
    groups, events = {}, []
    for word in strs:
        key = "".join(sorted(word))
        seen = key in groups
        groups.setdefault(key, []).append(word)
        events.append((word, key, seen, {k: list(v) for k, v in groups.items()}))
    return events, list(groups.values())


def trace_counts(word):
    """The 26 counters after each letter of the word is read: [(letter, index, counters so far)]."""
    count = [0] * 26
    events = []
    for ch in word:
        count[ord(ch) - ord("a")] += 1
        events.append((ch, ord(ch) - ord("a"), list(count)))
    return events


def comparisons_worst(n):
    """Worst case for the obvious way: every word is in a group of its own, so word k meets k groups."""
    return n * (n - 1) // 2
