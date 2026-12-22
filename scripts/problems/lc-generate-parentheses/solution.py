"""Generate Parentheses (LeetCode 22): every rung of the short, each a real solution.

Given n pairs of parentheses (1 to 8), return every well formed string made of them.
"""
from itertools import product


def is_valid(string):
    """Openers still waiting: never below zero, and zero at the end."""
    waiting = 0
    for bracket in string:
        waiting += 1 if bracket == "(" else -1
        if waiting < 0:
            return False
    return waiting == 0


def generate_parenthesis_brute(n):
    """The obvious way: build every string of 2n brackets, keep the valid ones."""
    answers = []
    for brackets in product("()", repeat=2 * n):
        string = "".join(brackets)
        if is_valid(string):
            answers.append(string)
    return answers


def generate_parenthesis(n):
    """Backtracking: only write a bracket that can still lead to a valid string."""
    answers, path = [], []

    def place(opened, closed):
        if closed == n:
            answers.append("".join(path))
            return
        if opened < n:
            path.append("(")
            place(opened + 1, closed)
            path.pop()
        if closed < opened:
            path.append(")")
            place(opened, closed + 1)
            path.pop()

    place(0, 0)
    return answers


# ---------- helpers for the figures and tests (not shown on cards) ----------

def generate_parenthesis_wrong_rule(n):
    """The bug on the watch-out card: a closer is allowed while any closer is left."""
    answers, path = [], []

    def place(opened, closed):
        if closed == n and opened == n:
            answers.append("".join(path))
            return
        if opened < n:
            path.append("(")
            place(opened + 1, closed)
            path.pop()
        if closed < n:
            path.append(")")
            place(opened, closed + 1)
            path.pop()

    place(0, 0)
    return answers


def trace(n):
    """The events of generate_parenthesis, for the walk figures.
    Each event is (kind, path, opened, closed): place (a bracket is written),
    found (the string is saved), undo (the last bracket is taken back)."""
    events, path = [], []

    def place(opened, closed):
        if closed == n:
            events.append(("found", "".join(path), opened, closed))
            return
        for bracket, allowed, o, c in (("(", opened < n, opened + 1, closed),
                                       (")", closed < opened, opened, closed + 1)):
            if allowed:
                path.append(bracket)
                events.append(("place", "".join(path), o, c))
                place(o, c)
                path.pop()
                events.append(("undo", "".join(path), opened, closed))

    place(0, 0)
    return events


def calls(n):
    """How many partial strings (the empty one included) generate_parenthesis visits."""
    return 1 + sum(1 for event in trace(n) if event[0] == "place")
