"""A toy database for two withdrawals that race. Not PostgreSQL: a small model of its documented rules.

Each withdrawal is one transaction with three steps: read the balance, write, commit.
Levels:
  read committed   each read sees what was committed when the read ran
  snapshot         reads see the data as of the transaction's first read; writing a row that someone
                   else committed since then aborts it (PostgreSQL calls this level Repeatable Read)
  serializable     snapshot, plus: commit aborts if anything it read has changed since its snapshot
Storage:
  row-abs   one balance row, the app writes back "what I read minus 4"
  row-sub   one balance row, the database subtracts 4 from the newest value
  entries   an append-only list of entries, the balance is their sum
An aborted transaction starts again from the top (retry="write" shows the mistake of redoing only the write).
"""

START = 5       # ether Alice has
AMOUNT = 4      # ether per withdrawal
NAMES = ("S1", "S2")


class Stop(Exception):
    pass


def fresh():
    return {"row": [(0, START)], "entries": [(0, START)], "seq": 0, "row_lock": None, "read_lock": None,
            "tx": {n: {"pc": 0, "status": "open", "snap": None, "read": None, "new": None, "aborts": 0} for n in NAMES},
            "log": []}


def clone(s):
    return {"row": list(s["row"]), "entries": list(s["entries"]), "seq": s["seq"], "row_lock": s["row_lock"],
            "read_lock": s["read_lock"], "tx": {n: dict(t) for n, t in s["tx"].items()}, "log": list(s["log"])}


def visible(versions, snap):
    return [v for seq, v in versions if snap is None or seq <= snap]


def balance(s, storage, snap=None):
    if storage == "entries":
        return sum(visible(s["entries"], snap))
    return visible(s["row"], snap)[-1]


def enabled(s, name, cfg):
    t = s["tx"][name]
    if t["status"] != "open":
        return False
    if t["pc"] == 0 and cfg.get("lock") and s["read_lock"] not in (None, name):
        return False   # waiting for the row lock
    if t["pc"] == 1 and cfg["storage"] != "entries" and s["row_lock"] not in (None, name):
        return False   # waiting for the other writer to finish
    return True


def release(s, name):
    for key in ("row_lock", "read_lock"):
        if s[key] == name:
            s[key] = None


def abort(s, name, cfg, why):
    release(s, name)
    t = s["tx"][name]
    t["aborts"] += 1
    s["log"].append((name, "abort", why))
    if cfg.get("retry") == "write":
        t["pc"], t["snap"] = 1, s["seq"]    # keeps the old value it read
    else:
        t["pc"], t["snap"], t["read"] = 0, None, None


def refuse(s, name, why):
    release(s, name)
    s["tx"][name]["status"] = "refused"
    s["log"].append((name, "refuse", why))


def step(s, name, cfg):
    level, storage = cfg["level"], cfg["storage"]
    t = s["tx"][name]
    if t["pc"] == 0:
        if cfg.get("lock"):
            s["read_lock"] = name
        t["snap"] = s["seq"]
        t["read"] = balance(s, storage)
        s["log"].append((name, "read", t["read"]))
        if t["read"] < AMOUNT:
            refuse(s, name, "not enough")
            return
        t["pc"] = 1
    elif t["pc"] == 1:
        if storage != "entries":
            if level != "read committed" and s["row"][-1][0] > t["snap"]:
                abort(s, name, cfg, "row changed since snapshot")
                return
            new = (t["read"] if storage == "row-abs" else balance(s, storage)) - AMOUNT
            if cfg.get("check") and new < 0:
                refuse(s, name, "rule: balance below zero")
                return
            t["new"], s["row_lock"] = new, name
        else:
            t["new"] = -AMOUNT
        s["log"].append((name, "write", t["new"]))
        t["pc"] = 2
    else:
        if level == "serializable":
            data = s["entries"] if storage == "entries" else s["row"]
            if data[-1][0] > t["snap"]:
                abort(s, name, cfg, "what it read has changed")
                return
        s["seq"] += 1
        s["entries" if storage == "entries" else "row"].append((s["seq"], t["new"]))
        t["status"] = "paid"
        s["log"].append((name, "commit", balance(s, storage)))
        release(s, name)


def paid_out(s):
    return AMOUNT * sum(t["status"] == "paid" for t in s["tx"].values())


def all_orders(cfg):
    """Every order the two transactions' steps can happen in. Returns the finished states."""
    done = []

    def go(s, depth):
        assert depth < 20
        ready = [n for n in NAMES if enabled(s, n, cfg)]
        if not ready:
            assert all(t["status"] != "open" for t in s["tx"].values()), "stuck"
            done.append(s)
            return
        for n in ready:
            nxt = clone(s)
            step(nxt, n, cfg)
            go(nxt, depth + 1)

    go(fresh(), 0)
    return done


def play(cfg, order):
    """Run one given order of steps, then finish whatever is still open."""
    s = fresh()
    for n in order:
        assert enabled(s, n, cfg), (n, s["log"])
        step(s, n, cfg)
    while any(t["status"] == "open" for t in s["tx"].values()):
        step(s, next(n for n in NAMES if enabled(s, n, cfg)), cfg)
    return s
