"""Valid Parentheses (LeetCode 20): every rung as its own function."""

PAIRS = ("()", "[]", "{}")


def cancel_round(s):
    """One round of the obvious way: remove every pair that touches, at the start of the round."""
    out, i = [], 0
    while i < len(s):
        if s[i:i + 2] in PAIRS:
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def is_valid_cancel(s):
    """The obvious way: cancel touching pairs, round after round, until nothing changes."""
    while (t := cancel_round(s)) != s:
        s = t
    return s == ""


def cancel_cost(s):
    """Characters read by is_valid_cancel: the whole string, once per round."""
    total = 0
    while True:
        total += len(s)
        t = cancel_round(s)
        if t == s:
            return total
        s = t


def is_valid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for c in s:
        if c not in pairs:
            stack.append(c)
        elif not stack:
            return False
        elif stack.pop() != pairs[c]:
            return False
    return not stack


def trace(s):
    """The events of is_valid, one per character, for the walk cards.

    Each event is (kind, index, stack after the event, partner index or None).
    kind is push, pop, mismatch or empty; the last item is ("end", ok).
    """
    pairs = {")": "(", "]": "[", "}": "{"}
    stack, events = [], []  # stack holds indexes
    for i, c in enumerate(s):
        if c in pairs:
            if not stack:
                events.append(("empty", i, [], None))
                return events, False
            top = stack[-1]
            if s[top] != pairs[c]:
                events.append(("mismatch", i, list(stack), top))
                return events, False
            stack.pop()
            events.append(("pop", i, list(stack), top))
        else:
            stack.append(i)
            events.append(("push", i, list(stack), None))
    return events, not stack


# The three bugs the "Watch out" card shows.
def bug_counts(s):
    """Counts each kind on its own: wrong, it ignores the order."""
    return all(s.count(o) == s.count(c) for o, c in PAIRS)


def bug_no_empty_check(s):
    """Pops without checking the stack: crashes on a closer with nothing open."""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for c in s:
        if c not in pairs:
            stack.append(c)
        elif stack.pop() != pairs[c]:
            return False
    return not stack


def bug_no_final_check(s):
    """Forgets to check the stack at the end: openers left over are missed."""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for c in s:
        if c not in pairs:
            stack.append(c)
        elif not stack:
            return False
        elif stack.pop() != pairs[c]:
            return False
    return True
