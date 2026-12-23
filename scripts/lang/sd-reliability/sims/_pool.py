"""A toy app server with 30 workers and three kinds of request: price, balance, history.

Time moves in ticks of 0.1 s. Each tick one request of each kind arrives (10 a second each).
A request takes a free worker or fails at once. Normal work takes 1 tick. From tick 0 the price
service hangs: a price request holds its worker for the time limit (then fails), or for ever.
"""
KINDS = ("price", "balance", "history")
WORKERS = 30
TICK_HZ = 10
RUN_S = 60


def run(pools=None, limit_s=None):
    """pools: None for one shared pool, or a dict kind -> workers (bulkheads)."""
    pools_cap = pools or {"all": WORKERS}
    assert sum(pools_cap.values()) == WORKERS
    busy = []                       # (release tick, pool); release None means never
    failed = dict.fromkeys(KINDS, 0)
    done = dict.fromkeys(KINDS, 0)
    all_stuck_at = None
    held = []                       # workers held by price calls, per tick
    for t in range(RUN_S * TICK_HZ):
        busy = [(r, p, k) for r, p, k in busy if r is None or r > t]
        for kind in KINDS:
            pool = kind if pools else "all"
            if sum(1 for _, p, _ in busy if p == pool) >= pools_cap[pool]:
                failed[kind] += 1
                continue
            if kind == "price":
                busy.append((None if limit_s is None else t + limit_s * TICK_HZ, pool, kind))
                failed[kind] += 1                  # it never gets an answer
            else:
                busy.append((t + 1, pool, kind))
                done[kind] += 1
        n = sum(1 for _, _, k in busy if k == "price")
        held.append(n)
        if all_stuck_at is None and n == WORKERS:
            all_stuck_at = (t + 1) / TICK_HZ
    return {"failed": failed, "done": done, "all_stuck_at": all_stuck_at, "held_max": max(held)}
