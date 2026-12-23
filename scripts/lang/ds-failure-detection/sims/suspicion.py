"""SWIM's suspect, refute and confirm rules on a five node toy network (Das and others, 2002).

Every node keeps its own view of N3: alive, suspect or faulty, with N3's incarnation number.
Alive with a higher incarnation clears a suspicion. A suspicion that times out becomes faulty.
News rides on the next pings: each period, every node that has news tells one random other node
(the ping) and that node answers (the ack), so both ends end up with it.
"""
import random

NODES = ["N1", "N2", "N3", "N4", "N5"]
TIMEOUT = 4  # periods a suspicion waits before it becomes faulty


def merge(view, news):
    """Return the winning (state, incarnation) by SWIM's preference rules."""
    state, inc = view
    new_state, new_inc = news
    if state == "faulty":
        return view
    if new_state == "faulty":
        return news
    if new_state == "alive":
        return news if new_inc > inc else view
    # suspect
    if state == "alive":
        return news if new_inc >= inc else view
    return news if new_inc > inc else view


def run(n3_is_up, seed):
    """N1 suspects N3 in period 0. Returns (periods log, final views)."""
    rng = random.Random(seed)
    view = {n: ("alive", 0) for n in NODES}
    view["N1"] = ("suspect", 0)
    since = {"N1": 0}
    log = []
    for period in range(1, 12):
        for a in NODES:
            if a == "N3" and not n3_is_up:
                continue
            b = rng.choice([x for x in NODES if x != a])
            if b == "N3" and not n3_is_up:
                continue
            for src, dst in ((a, b), (b, a)):
                before = view[dst]
                view[dst] = merge(view[dst], view[src])
                if view[dst][0] == "suspect" and before[0] != "suspect":
                    since[dst] = period
        if n3_is_up and view["N3"][0] == "suspect":
            view["N3"] = ("alive", view["N3"][1] + 1)  # N3 heard it is suspected: it refutes
            log.append(f"period {period}: N3 hears the rumour and answers alive, number {view['N3'][1]}")
        for n in NODES:
            if view[n][0] == "suspect" and period - since[n] >= TIMEOUT:
                view[n] = ("faulty", view[n][1])
                log.append(f"period {period}: {n} declares N3 faulty")
    return log, view


up_log, up = run(True, 7)
down_log, down = run(False, 7)
print("N3 alive but unlucky:")
print("\n".join("  " + x for x in up_log))
print("  end: " + " ".join(f"{n}={up[n][0]}" for n in NODES if n != "N3"))
print("N3 crashed:")
print("\n".join("  " + x for x in down_log))
print("  end: " + " ".join(f"{n}={down[n][0]}" for n in NODES if n != "N3"))

assert all(up[n] == ("alive", 1) for n in NODES), up
assert not any("faulty" in x for x in up_log)
assert all(down[n][0] == "faulty" for n in NODES if n != "N3"), down
