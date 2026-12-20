from collections import deque


def count_needs(nodes, edges):
    after = {v: [] for v in nodes}
    need = {v: 0 for v in nodes}
    for a, b in edges:
        after[a].append(b)
        need[b] += 1
    return after, need


def topo_order(nodes, edges):
    after, need = count_needs(nodes, edges)
    ready = deque(v for v in nodes
                  if need[v] == 0)
    order = []
    while ready:
        v = ready.popleft()
        order.append(v)
        for w in after[v]:
            need[w] -= 1
            if need[w] == 0:
                ready.append(w)
    return order


def can_finish(nodes, edges):
    order = topo_order(nodes, edges)
    return len(order) == len(nodes)


def count_rounds(nodes, edges):
    after, need = count_needs(nodes, edges)
    ready = [v for v in nodes
             if need[v] == 0]
    rounds = taken = 0
    while ready:
        rounds += 1
        taken += len(ready)
        nxt = []
        for v in ready:
            for w in after[v]:
                need[w] -= 1
                if need[w] == 0:
                    nxt.append(w)
        ready = nxt
    if taken < len(nodes):
        return None
    return rounds


# ---------- the example on the cards (used by the tests and figures.py) ----------
COURSES = ["Code", "Data", "Graphs", "Math", "Project", "Web"]      # listed alphabetically
ARROWS = [("Code", "Data"), ("Code", "Web"), ("Data", "Graphs"), ("Math", "Data"),
          ("Math", "Graphs"), ("Graphs", "Project"), ("Web", "Project")]
CYCLE_NODES = ["Code", "Data", "Graphs", "Web"]
CYCLE_ARROWS = [("Code", "Data"), ("Data", "Graphs"), ("Graphs", "Web"), ("Web", "Data")]


def kahn_trace(nodes, edges):
    """Events of the walk: ('start', counts, queue), then per take
    ('take', v, [(w, new_count, joined)], queue after)."""
    after, need = count_needs(nodes, edges)
    ready = deque(v for v in nodes if need[v] == 0)
    events = [("start", dict(need), list(ready))]
    while ready:
        v = ready.popleft()
        drops = []
        for w in after[v]:
            need[w] -= 1
            drops.append((w, need[w], need[w] == 0))
            if need[w] == 0:
                ready.append(w)
        events.append(("take", v, drops, list(ready)))
    return events


def round_trace(nodes, edges):
    after, need = count_needs(nodes, edges)
    ready = [v for v in nodes if need[v] == 0]
    rounds = []
    while ready:
        rounds.append(list(ready))
        nxt = []
        for v in ready:
            for w in after[v]:
                need[w] -= 1
                if need[w] == 0:
                    nxt.append(w)
        ready = nxt
    return rounds
