"""Meeting Rooms (LeetCode 252): every rung as its own function.

A meeting is [start, end] with start < end. Two meetings clash when each one
starts before the other ends. Meetings that only touch (one ends at 11, the
next starts at 11) do not clash.
"""


def clash(a, b):
    return a[0] < b[1] and b[0] < a[1]


def can_attend_all_pairs(intervals):
    """The obvious way: compare every meeting with every other one."""
    n = len(intervals)
    for i in range(n):
        for j in range(i + 1, n):
            if clash(intervals[i], intervals[j]):
                return False
    return True


def can_attend_all(intervals):
    """Sort by start, then compare each meeting with the one before it."""
    meetings = sorted(intervals)
    for i in range(1, len(meetings)):
        if meetings[i][0] < meetings[i - 1][1]:
            return False
    return True


def pair_trace(intervals):
    """The checks of can_attend_all_pairs, one per pair, for the obvious-way card."""
    events, n = [], len(intervals)
    for i in range(n):
        for j in range(i + 1, n):
            if clash(intervals[i], intervals[j]):
                events.append((i, j, True))
                return events, False
            events.append((i, j, False))
    return events, True


def walk_trace(intervals):
    """The checks of can_attend_all, one per neighbour pair, for the walk cards.

    Each event is (i, start_i, end_before, clash). Returns the sorted meetings too.
    """
    meetings = sorted(intervals)
    events = []
    for i in range(1, len(meetings)):
        bad = meetings[i][0] < meetings[i - 1][1]
        events.append((i, meetings[i][0], meetings[i - 1][1], bad))
        if bad:
            return meetings, events, False
    return meetings, events, True
