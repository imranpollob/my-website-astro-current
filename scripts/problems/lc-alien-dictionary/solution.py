"""Alien Dictionary (LeetCode 269, NeetCode "Foreign Dictionary"): every rung of the short.

The words are claimed to be sorted by an unknown order of the letters. Return the
letters that appear, in an order that keeps the words sorted, or "" when no order
does. Any valid order is accepted.
"""
from collections import deque
from itertools import permutations


def letters_of(words):
    """The distinct letters, in the order they first appear."""
    return list(dict.fromkeys("".join(words)))


def in_order(words, order):
    """True when the words are sorted under this order of the letters."""
    rank = {c: i for i, c in enumerate(order)}
    keys = [[rank[c] for c in w] for w in words]
    return all(a <= b for a, b in zip(keys, keys[1:]))


def alien_order_brute(words):
    """The obvious way: try every order of the letters, in alphabetical order."""
    for order in permutations(sorted(letters_of(words))):
        if in_order(words, order):
            return "".join(order)
    return ""


def read_rules(words):
    after = {c: [] for c in "".join(words)}
    need = {c: 0 for c in after}
    for a, b in zip(words, words[1:]):
        if a != b and a.startswith(b):
            return None
        for x, y in zip(a, b):
            if x != y:
                after[x].append(y)
                need[y] += 1
                break
    return after, need


def topo_order(after, need):
    ready = deque(c for c in after
                  if need[c] == 0)
    order = []
    while ready:
        c = ready.popleft()
        order.append(c)
        for d in after[c]:
            need[d] -= 1
            if need[d] == 0:
                ready.append(d)
    return order


def alien_order(words):
    rules = read_rules(words)
    if rules is None:
        return ""
    after, need = rules
    order = topo_order(after, need)
    if len(order) < len(after):
        return ""
    return "".join(order)


# ---------- traces for the figures ----------
def pair_trace(words):
    """One entry per neighbour pair: (i, kind, pos, x, y).
    kind is 'rule' (first difference at pos, x before y), 'prefix' (the first is a start of
    the second: no rule), 'same', or 'bad' (a longer word before its own start)."""
    out = []
    for i, (a, b) in enumerate(zip(words, words[1:])):
        if a != b and a.startswith(b):
            out.append((i, "bad", len(b), None, None))
            break
        for pos, (x, y) in enumerate(zip(a, b)):
            if x != y:
                out.append((i, "rule", pos, x, y))
                break
        else:
            out.append((i, "same" if a == b else "prefix", min(len(a), len(b)), None, None))
    return out


def kahn_trace(after, need):
    """('start', counts, queue), then per take ('take', c, [(d, new_count, joined)], queue after)."""
    need = dict(need)
    ready = deque(c for c in after if need[c] == 0)
    events = [("start", dict(need), list(ready))]
    while ready:
        c = ready.popleft()
        drops = []
        for d in after[c]:
            need[d] -= 1
            drops.append((d, need[d], need[d] == 0))
            if need[d] == 0:
                ready.append(d)
        events.append(("take", c, drops, list(ready)))
    return events


def brute_trace(words):
    """Every order the obvious way tries, with the first neighbour pair it breaks (None if it works)."""
    out = []
    for order in permutations(sorted(letters_of(words))):
        rank = {c: i for i, c in enumerate(order)}
        keys = [[rank[c] for c in w] for w in words]
        bad = next((i for i in range(len(words) - 1) if keys[i] > keys[i + 1]), None)
        out.append(("".join(order), bad))
        if bad is None:
            break
    return out
