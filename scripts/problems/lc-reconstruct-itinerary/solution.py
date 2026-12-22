"""LeetCode 332, Reconstruct Itinerary: every rung of the lc-reconstruct-itinerary short, and the traces its figures show.

Each rung takes the tickets as (from, to) pairs and returns the list of airports in the order they are visited.
"""
from collections import Counter, defaultdict

TICKETS = [("CAI", "DEL"), ("JFK", "AMS"), ("DEL", "JFK"), ("CAI", "AMS"), ("JFK", "DEL"), ("AMS", "CAI"), ("DEL", "CAI")]


# ---------- the tempting shortcut: always fly to the first name ----------
def always_first(tickets):
    """Not a solution. Returns the trip until it is stuck, and the tickets left over."""
    left, trip = sorted(tickets), ["JFK"]
    while True:
        nxt = next((t for t in left if t[0] == trip[-1]), None)
        if nxt is None:
            return trip, left
        left.remove(nxt)
        trip.append(nxt[1])


# ---------- rung 1: take tickets back and try others ----------
def try_every_order(tickets):
    tickets = sorted(tickets)
    used = [False] * len(tickets)
    trip = ["JFK"]

    def fly():
        if len(trip) == len(tickets) + 1:
            return True
        for i, (start, end) in enumerate(tickets):
            if start == trip[-1] and not used[i]:
                used[i] = True
                trip.append(end)
                if fly():
                    return True
                trip.pop()
                used[i] = False
        return False

    fly()
    return trip


# ---------- rung 2: write each airport down when it has no tickets left (the code cards) ----------
def sort_tickets(tickets):
    out = defaultdict(list)
    for start, end in tickets:
        out[start].append(end)
    for ends in out.values():
        ends.sort(reverse=True)
    return out


def find_itinerary(tickets):
    out = sort_tickets(tickets)
    written = []

    def visit(airport):
        while out[airport]:
            visit(out[airport].pop())
        written.append(airport)

    visit("JFK")
    return written[::-1]


# ---------- the same idea with an explicit trail ----------
def find_itinerary_trail(tickets):
    return [a for kind, a in trail_trace(tickets) if kind == "write"][::-1]


# ---------- the bug on the watch out card: write on arrival ----------
def write_on_arrival(tickets):
    out, written = sort_tickets(tickets), []

    def visit(airport):
        written.append(airport)
        while out[airport]:
            visit(out[airport].pop())

    visit("JFK")
    return written


# ---------- traces and counts for the figures ----------
def trail_trace(tickets):
    """('fly', airport) when a ticket is used, ('write', airport) when the trail's last airport has no tickets left."""
    out = sort_tickets(tickets)
    trail, steps = ["JFK"], []
    while trail:
        here = trail[-1]
        if out[here]:
            trail.append(out[here].pop())
            steps.append(("fly", trail[-1]))
        else:
            steps.append(("write", trail.pop()))
    return steps


def order_trace(tickets):
    """What try_every_order does: ('fly', start, end) and ('back', start, end)."""
    tickets = sorted(tickets)
    used, here, steps = [False] * len(tickets), ["JFK"], []

    def fly():
        if all(used):
            return True
        for i, (start, end) in enumerate(tickets):
            if start == here[-1] and not used[i]:
                used[i] = True
                here.append(end)
                steps.append(("fly", start, end))
                if fly():
                    return True
                here.pop()
                used[i] = False
                steps.append(("back", start, end))
        return False

    fly()
    return steps


def flights_tried(tickets):
    """Tickets tried by try_every_order, without storing the steps."""
    return sum(kind == "fly" for kind, _, _ in order_trace(tickets))


def in_and_out(tickets):
    """airport -> (tickets in, tickets out)"""
    ins, outs = Counter(e for _, e in tickets), Counter(s for s, _ in tickets)
    return {a: (ins[a], outs[a]) for a in sorted(set(ins) | set(outs))}


def one_way_pile(k):
    """AMS is one way, with k round trips behind it. A round trip from JFK to ZRH has to come first."""
    pile = [("JFK", "AMS"), ("JFK", "ZRH"), ("ZRH", "JFK")]
    for i in range(k):
        pile += [("AMS", f"B{i:02d}"), (f"B{i:02d}", "AMS")]
    return pile


def one_way_flights(k):
    """flights_tried(one_way_pile(k)) as a formula: every order of the k round trips fails, then one works.

    There are k * (k - 1) * ... (j terms) ways to start with j round trips, and each adds two flights.
    """
    tries, ways = 0, 1
    for j in range(k):
        ways *= k - j
        tries += 2 * ways
    return 1 + tries + 3 + 2 * k


def every_trip(tickets):
    """Every different valid trip, found by trying all the ticket orders one flight at a time, in no useful order."""
    trips = {(("JFK",), tuple(tickets))}
    for _ in tickets:
        trips = {(trip + (e,), left[:i] + left[i + 1:])
                 for trip, left in trips for i, (s, e) in enumerate(left) if s == trip[-1]}
    return sorted({trip for trip, _ in trips})
