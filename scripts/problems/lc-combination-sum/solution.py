"""Combination Sum (LeetCode 39): every rung of the short, each a real solution.

Return every group of the given numbers (a number may be used again and again) that
adds up to the target. Two groups are the same when they use each number equally often.
"""


def combination_sum_orders(candidates, target):
    """The obvious way: build every ordered sequence, then merge the orders of one group."""
    found = set()

    def extend(path, rest):
        if rest == 0:
            found.add(tuple(sorted(path)))
            return
        for number in candidates:
            if number <= rest:
                path.append(number)
                extend(path, rest - number)
                path.pop()

    extend([], target)
    return [list(group) for group in sorted(found)]


def combination_sum_forward(candidates, target):
    """Only pick forward: the next number is the same one or a later one."""
    answers, path = [], []

    def pick(start, rest):
        if rest == 0:
            answers.append(path[:])
            return
        for i in range(start, len(candidates)):
            if candidates[i] <= rest:
                path.append(candidates[i])
                pick(i, rest - candidates[i])
                path.pop()

    pick(0, target)
    return answers


def combination_sum(candidates, target):
    candidates = sorted(candidates)
    answers, path = [], []

    def pick(start, rest):
        if rest == 0:
            answers.append(path[:])
            return
        for i in range(start, len(candidates)):
            if candidates[i] > rest:
                break
            path.append(candidates[i])
            pick(i, rest - candidates[i])
            path.pop()

    pick(0, target)
    return answers


# ---------- helpers for the figures and tests (not shown on cards) ----------

def combination_sum_no_copy(candidates, target):
    """The bug on the watch-out card: saving the path itself instead of a copy."""
    candidates = sorted(candidates)
    answers, path = [], []

    def pick(start, rest):
        if rest == 0:
            answers.append(path)
            return
        for i in range(start, len(candidates)):
            if candidates[i] > rest:
                break
            path.append(candidates[i])
            pick(i, rest - candidates[i])
            path.pop()

    pick(0, target)
    return answers


def orders_trace(candidates, target):
    """How the obvious way runs: (calls, every ordered sequence that adds up, in call order,
    and the dead ends: sequences that stop with something left and nothing that fits)."""
    calls, sequences, dead = [0], [], []

    def extend(path, rest):
        calls[0] += 1
        if rest == 0:
            sequences.append(tuple(path))
            return
        fitted = False
        for number in candidates:
            if number <= rest:
                fitted = True
                path.append(number)
                extend(path, rest - number)
                path.pop()
        if not fitted:
            dead.append((tuple(path), rest))

    extend([], target)
    return calls[0], sequences, dead


def forward_trace(candidates, target):
    """The events of combination_sum_forward on sorted candidates, for the walk figures.
    Each event is (kind, path, rest): place (a number is picked, rest is what is left),
    found, dead (nothing fits and rest > 0), undo."""
    candidates = sorted(candidates)
    events, path = [], []

    def pick(start, rest):
        if rest == 0:
            events.append(("found", tuple(path), 0))
            return
        fitted = False
        for i in range(start, len(candidates)):
            if candidates[i] <= rest:
                fitted = True
                path.append(candidates[i])
                events.append(("place", tuple(path), rest - candidates[i]))
                pick(i, rest - candidates[i])
                events.append(("undo", tuple(path), rest - candidates[i]))
                path.pop()
        if not fitted:
            events.append(("dead", tuple(path), rest))

    pick(0, target)
    return events


def work(candidates, target, early_stop):
    """(calls, checks) of the forward rungs: a check is one look at candidates[i] in a loop."""
    candidates = sorted(candidates)
    calls = checks = 0

    def pick(start, rest):
        nonlocal calls, checks
        calls += 1
        if rest == 0:
            return
        for i in range(start, len(candidates)):
            checks += 1
            if candidates[i] > rest:
                if early_stop:
                    break
                continue
            pick(i, rest - candidates[i])

    pick(0, target)
    return calls, checks


def loop_trace(candidates, start, rest):
    """One loop of the last rung: ('take', number) or ('stop', number) when it breaks."""
    out = []
    for i in range(start, len(candidates)):
        if candidates[i] > rest:
            out.append(("stop", candidates[i]))
            break
        out.append(("take", candidates[i]))
    return out
