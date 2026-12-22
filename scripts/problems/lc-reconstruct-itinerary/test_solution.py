import math
import random
import sys
from collections import Counter
from itertools import permutations

import pytest

sys.dont_write_bytecode = True
from solution import (TICKETS, always_first, every_trip, find_itinerary, find_itinerary_trail, flights_tried,  # noqa: E402
                      in_and_out, one_way_flights, one_way_pile, order_trace, sort_tickets, trail_trace, try_every_order,
                      write_on_arrival)

RUNGS = [try_every_order, find_itinerary, find_itinerary_trail]
FAST = RUNGS[1:]
ANSWER = "JFK AMS CAI DEL JFK DEL CAI AMS".split()


def pairs(trip):
    return list(zip(trip, trip[1:]))


def by_permutation(tickets):
    """The oracle: every order of the tickets, kept when each flight leaves from where the last one landed."""
    best = None
    for order in permutations(tickets):
        if order[0][0] == "JFK" and all(a[1] == b[0] for a, b in zip(order, order[1:])):
            trip = ["JFK"] + [e for _, e in order]
            best = trip if best is None or trip < best else best
    return best


# ---------- the official LeetCode examples ----------
@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("tickets,expected", [
    ([["MUC", "LHR"], ["JFK", "MUC"], ["SFO", "SJC"], ["LHR", "SFO"]], ["JFK", "MUC", "LHR", "SFO", "SJC"]),
    ([["JFK", "SFO"], ["JFK", "ATL"], ["SFO", "ATL"], ["ATL", "JFK"], ["ATL", "SFO"]],
     ["JFK", "ATL", "JFK", "SFO", "ATL", "SFO"]),
])
def test_official(rung, tickets, expected):
    assert rung(tickets) == expected


# ---------- our example ----------
@pytest.mark.parametrize("rung", RUNGS + [by_permutation])
def test_our_example(rung):
    assert rung(TICKETS) == ANSWER


def test_example_properties():
    trips = every_trip(TICKETS)
    assert list(trips[0]) == ANSWER and len(trips) > 1
    assert tuple("JFK DEL JFK AMS CAI DEL CAI AMS".split()) in trips
    trip, left = always_first(TICKETS)
    assert trip == ["JFK", "AMS", "CAI", "AMS"] and len(left) == 4
    assert in_and_out(TICKETS) == {"AMS": (2, 1), "CAI": (2, 2), "DEL": (2, 2), "JFK": (1, 2)}
    assert {t[-1] for t in trips} == {"AMS"}


# ---------- edge cases ----------
@pytest.mark.parametrize("rung", RUNGS + [by_permutation])
@pytest.mark.parametrize("tickets,expected", [
    ([("JFK", "AMS")], "JFK AMS"),
    ([("JFK", "AMS"), ("JFK", "AMS"), ("AMS", "JFK")], "JFK AMS JFK AMS"),               # the same ticket twice
    ([("JFK", "AMS"), ("JFK", "DEL"), ("DEL", "JFK")], "JFK DEL JFK AMS"),               # the first name is one way
    ([("JFK", "AMS"), ("AMS", "JFK"), ("JFK", "DEL"), ("DEL", "JFK")], "JFK AMS JFK DEL JFK"),   # ends where it began
])
def test_edges(rung, tickets, expected):
    assert rung(tickets) == expected.split()


# ---------- random cases ----------
def random_pile(rnd, names, flights):
    here, pile = "JFK", []
    for _ in range(flights):
        there = rnd.choice([n for n in names if n != here])
        pile.append((here, there))
        here = there
    rnd.shuffle(pile)
    return pile


def test_random_against_permutations():
    rnd = random.Random(1)
    twice = stuck = 0
    for _ in range(1500):
        pile = random_pile(rnd, ["JFK", "AMS", "CAI", "DEL", "NRT"][:rnd.randint(2, 5)], rnd.randint(1, 6))
        twice += max(Counter(pile).values()) > 1
        stuck += bool(always_first(pile)[1])
        want = by_permutation(pile)
        assert list(every_trip(pile)[0]) == want
        for rung in RUNGS:
            assert rung(pile) == want, (rung.__name__, pile)
    assert twice > 200 and stuck > 100


def test_random_bigger():
    rnd = random.Random(2)
    for _ in range(1500):
        pile = random_pile(rnd, ["JFK", "AMS", "CAI", "DEL", "NRT", "ZRH", "BKK"][:rnd.randint(3, 7)], rnd.randint(7, 12))
        want = try_every_order(pile)
        assert Counter(pairs(want)) == Counter(pile)
        for rung in FAST:
            assert rung(pile) == want, (rung.__name__, pile)


def test_at_the_limit():
    rnd = random.Random(3)
    names = ["JFK"] + [f"A{c}{d}" for c in "ABCDE" for d in "ABCDE"]
    for _ in range(100):
        pile = random_pile(rnd, names, 300)
        got = find_itinerary(pile)                                 # 301 calls deep at most: the default limit is fine
        assert got == find_itinerary_trail(pile) and Counter(pairs(got)) == Counter(pile)


# ---------- the claims the cards make ----------
def test_obvious_walk():
    steps = order_trace(TICKETS)
    assert [(k, e if k == "fly" else s) for k, s, e in steps] == [
        ("fly", "AMS"), ("fly", "CAI"), ("fly", "AMS"), ("back", "CAI"),
        ("fly", "DEL"), ("fly", "CAI"), ("fly", "AMS"), ("back", "CAI"), ("back", "DEL"),
        ("fly", "JFK"), ("fly", "DEL"), ("fly", "CAI"), ("fly", "AMS")]
    assert flights_tried(TICKETS) == 10


def test_trail_walk():
    assert trail_trace(TICKETS) == [
        ("fly", "AMS"), ("fly", "CAI"), ("fly", "AMS"), ("write", "AMS"),
        ("fly", "DEL"), ("fly", "CAI"), ("write", "CAI"),
        ("fly", "JFK"), ("fly", "DEL"), ("write", "DEL"),
        ("write", "JFK"), ("write", "DEL"), ("write", "CAI"), ("write", "AMS"), ("write", "JFK")]
    assert dict(sort_tickets(TICKETS)) == {"CAI": ["DEL", "AMS"], "JFK": ["DEL", "AMS"], "DEL": ["JFK", "CAI"], "AMS": ["CAI"]}


def test_first_trap_is_the_last_stop():
    rnd = random.Random(4)
    for _ in range(1000):
        pile = random_pile(rnd, ["JFK", "AMS", "CAI", "DEL"], rnd.randint(1, 9))
        ends = {t[-1] for t in every_trip(pile)}
        assert ends == {always_first(pile)[0][-1]}                 # one possible last stop, and the first trap is it
        gaps = {a: o - i for a, (i, o) in in_and_out(pile).items() if o != i}
        assert gaps in ({}, {"JFK": 1, next(iter(ends)): -1})


def test_side_trips_come_back():
    """After the first write, every new side trip gets stuck at the airport it left from."""
    rnd = random.Random(5)
    side = 0
    for _ in range(1000):
        pile = random_pile(rnd, ["JFK", "AMS", "CAI", "DEL", "NRT"], rnd.randint(4, 14))
        out, trail, left_from, wrote = sort_tickets(pile), ["JFK"], None, False
        while trail:
            if out[trail[-1]]:
                if wrote and left_from is None:
                    left_from, side = trail[-1], side + 1
                trail.append(out[trail[-1]].pop())
            else:
                a = trail.pop()
                assert left_from in (None, a)
                left_from, wrote = None, True
    assert side > 300


def test_one_way_pile():
    for k in range(1, 7):
        pile = one_way_pile(k)
        assert len(pile) == 2 * k + 3
        assert flights_tried(pile) == one_way_flights(k)
        assert try_every_order(pile) == find_itinerary(pile)
        steps = trail_trace(pile)
        assert sum(kind == "fly" for kind, _ in steps) == len(pile) and len(steps) == 2 * len(pile) + 1
        assert sum(kind == "back" and e == "AMS" and s == "JFK" for kind, s, e in order_trace(pile)) == 1
    assert [one_way_flights(k) for k in (3, 4, 10)] == [40, 140, 19728224]
    assert [math.factorial(k) for k in (3, 4, 10)] == [6, 24, 3628800]
    assert len(one_way_pile(4)) == 11 and len(one_way_pile(10)) == 23


def test_three_round_trips_card():
    pile = one_way_pile(3)
    assert len(pile) == 9 and find_itinerary(pile)[:4] == ["JFK", "ZRH", "JFK", "AMS"]


def test_watch_out():
    bad = write_on_arrival(TICKETS)
    assert bad == "JFK AMS CAI AMS DEL CAI JFK DEL".split()
    assert [p for p in pairs(bad) if p not in TICKETS] == [("AMS", "DEL"), ("CAI", "JFK")]


def jumps(tickets):
    """Departures in the answer that skip a smaller unused name: (airport, taken, skipped, tickets out still unused after it)."""
    left, found = list(tickets), []
    trip = find_itinerary(tickets)
    for i, (here, there) in enumerate(pairs(trip)):
        first = min(e for s, e in left if s == here)
        if first != there:
            last = max(j for j, p in enumerate(pairs(trip)) if p == (here, first))
            found.append((here, there, first, here in trip[last + 1:-1]))
        left.remove((here, there))
    return found


def test_a_name_jumps_ahead_only_when_the_first_never_comes_back():
    assert jumps(TICKETS) == [("CAI", "DEL", "AMS", False), ("DEL", "JFK", "CAI", False)]
    rnd = random.Random(6)
    seen = 0
    for _ in range(2000):
        for *_, back in jumps(random_pile(rnd, ["JFK", "AMS", "CAI", "DEL", "NRT"], rnd.randint(3, 14))):
            seen += 1
            assert not back
    assert seen > 300
