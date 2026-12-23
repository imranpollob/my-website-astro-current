"""One server, first come first served, for the overload sims.

Times are kept in whole milliseconds so every run prints the same numbers.
"""

SERVICE_MS = 100          # the server finishes ten requests a second
ARRIVE_EVERY_MS = None    # set per run
GIVE_UP_MS = 5000         # the wallet stops waiting after five seconds


def run(rate, seconds, line=None):
    """rate requests a second, evenly spaced, for `seconds` seconds.

    line = the most requests allowed to wait (not counting the one being served);
    None means no limit. Returns a list of (arrive_ms, done_ms or None if refused).
    """
    out, done = [], []        # done = finish times of accepted requests, in order
    first = 0                 # index of the oldest request not yet finished
    free_at = 0
    for i in range(rate * seconds):
        t = i * 1000 // rate
        while first < len(done) and done[first] <= t:
            first += 1
        inside = len(done) - first       # waiting plus being served
        if line is not None and inside >= line + 1:
            out.append((t, None))
            continue
        free_at = max(free_at, t) + SERVICE_MS
        done.append(free_at)
        out.append((t, free_at))
    return out


def stats(reqs):
    accepted = [(a, d) for a, d in reqs if d is not None]
    useful = [(a, d) for a, d in accepted if d - a <= GIVE_UP_MS]
    return {
        "sent": len(reqs),
        "accepted": len(accepted),
        "refused": len(reqs) - len(accepted),
        "useful": len(useful),
        "late": len(accepted) - len(useful),
        "worst_ms": max(d - a for a, d in accepted),
    }


def waiting_at(reqs, t):
    """Requests inside (waiting or being served) at time t ms."""
    return sum(1 for a, d in reqs if d is not None and a <= t < d)
