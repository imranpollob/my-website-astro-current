"""Happens-before, Lamport clocks and vector clocks for a toy run of a few servers.

An event is (server, kind, label). kind is "step", "send" or "recv"; a recv names the label of
its send. A run is a list of events in an order in which they could really occur.
"""


class Event:
    def __init__(self, server, kind, label, of=None):
        self.server, self.kind, self.label, self.of = server, kind, label, of


def lamport(run):
    """IR1: add one for every event. IR2: a receipt jumps past the number on the message."""
    clock, stamp = {}, {}
    for e in run:
        c = clock.get(e.server, 0)
        if e.kind == "recv":
            c = max(c, stamp[e.of])
        clock[e.server] = stamp[e.label] = c + 1
    return stamp


def vector(run, servers):
    """Each server ticks its own slot; a receipt first takes the larger number in every slot."""
    clock = {s: [0] * len(servers) for s in servers}
    stamp = {}
    for e in run:
        v = list(clock[e.server])
        if e.kind == "recv":
            v = [max(a, b) for a, b in zip(v, stamp[e.of])]
        v[servers.index(e.server)] += 1
        clock[e.server] = v
        stamp[e.label] = tuple(v)
    return stamp


def happens_before(run):
    """Brute force, with no clocks: follow same-server order and send-to-receipt edges."""
    nxt = {e.label: [] for e in run}
    last = {}
    for e in run:
        if e.server in last:
            nxt[last[e.server]].append(e.label)
        last[e.server] = e.label
        if e.kind == "recv":
            nxt[e.of].append(e.label)
    reach = {}
    for start in nxt:
        seen, todo = set(), list(nxt[start])
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                todo += nxt[x]
        reach[start] = seen
    return reach


def before(u, v):
    """Vector u is before v: no slot is larger, and they differ."""
    return all(a <= b for a, b in zip(u, v)) and u != v


def concurrent(u, v):
    return not before(u, v) and not before(v, u) and u != v
