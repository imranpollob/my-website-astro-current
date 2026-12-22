"""LeetCode 846, Hand of Straights. Every rung of the short as its own function.

Each one answers: can the whole hand be split into groups of `size` cards
with consecutive values?
"""
from collections import Counter


def can_group_every_run(hand, size, stats=None):
    """The obvious way: try any group that fits, and back up when stuck.

    stats, if given, records every call and every distinct set of leftovers.
    """
    if len(hand) % size:
        return False
    left = Counter(hand)

    def solve():
        if stats is not None:
            stats["calls"] += 1
            stats["states"].add(tuple(sorted((+left).items())))
        if not +left:
            return True
        for start in list(left):  # the order the cards first appear in the hand
            run = range(start, start + size)
            if all(left[v] for v in run):
                for v in run:
                    left[v] -= 1
                found = solve()
                for v in run:
                    left[v] += 1
                if found:
                    return True
        return False

    return solve()


def can_group_from_list(hand, size):
    """Lowest card first, taking one group at a time out of a sorted list."""
    if len(hand) % size:
        return False
    cards = sorted(hand)
    while cards:
        low = cards[0]
        for v in range(low, low + size):
            if v not in cards:
                return False
            cards.remove(v)
    return True


def is_n_straight_hand(hand, size):
    if len(hand) % size:
        return False
    count = Counter(hand)
    for low in sorted(count):
        need = count[low]
        if need:
            for v in range(low, low + size):
                if count[v] < need:
                    return False
                count[v] -= need
    return True


def hand_order_shortcut(hand, size):
    """The Watch out bug: start groups in the order the cards are held."""
    if len(hand) % size:
        return False
    count = Counter(hand)
    for low in count:
        need = count[low]
        if need:
            for v in range(low, low + size):
                if count[v] < need:
                    return False
                count[v] -= need
    return True


def every_run_trace(hand, size):
    """The first-level choices of the obvious way: (start, leftovers, solved)."""
    out = []
    left = Counter(hand)
    for start in list(left):
        run = list(range(start, start + size))
        if not all(left[v] for v in run):
            continue
        rest = sorted((left - Counter(run)).elements())
        solved = can_group_every_run(rest, size)
        out.append((start, rest, solved))
        if solved:
            break
    return out


def list_trace(hand, size):
    """The list rung, one group per record: (group, cards left after it)."""
    cards = sorted(hand)
    records = []
    while cards:
        low = cards[0]
        group = list(range(low, low + size))
        for v in group:
            cards.remove(v)
        records.append((group, list(cards)))
    return records


def count_trace(hand, size):
    """The counting rung, one record per distinct value, in the order visited.

    Each record is (low, need, counts after). `need` is 0 for a skipped value.
    A record with need > the count of some value in its group ends the trace,
    and its counts are None.
    """
    count = Counter(hand)
    records = []
    for low in sorted(count):
        need = count[low]
        run = range(low, low + size)
        if any(count[v] < need for v in run):
            records.append((low, need, None))
            break
        if need:
            for v in run:
                count[v] -= need
        records.append((low, need, dict(sorted(count.items()))))
    return records


def list_moves(hand, size):
    """Cards shifted by the list rung's removals: each removal moves every
    card behind the removed one up by one place."""
    cards = sorted(hand)
    moves = 0
    while cards:
        low = cards[0]
        for v in range(low, low + size):
            moves += len(cards) - cards.index(v) - 1
            cards.remove(v)
    return moves


def count_steps(hand, size):
    """How many times the counting rung's inner loop takes from a count."""
    count = Counter(hand)
    steps = 0
    for low in sorted(count):
        need = count[low]
        if need:
            for v in range(low, low + size):
                if count[v] < need:
                    return steps
                count[v] -= need
                steps += 1
    return steps
