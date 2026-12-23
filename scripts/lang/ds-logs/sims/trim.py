"""What trimming a log does: retention drops old entries, compaction keeps the latest per key."""
from _log import MAIN, apply, replay

changes, totals, table = [], [], {}
for src, dst, n in MAIN:
    for who, d in ((src, -n), (dst, n)):
        if who == "Alice":
            changes.append(d)
    apply(table, (src, dst, n))
    if "Alice" in (src, dst):
        totals.append(table["Alice"])
print("Alice changes", *(f"{d:+d}" for d in changes))
print("Alice balances", *totals)
assert sum(changes) == totals[-1] == 2


def compact(entries):
    """Keep only the latest value for each key."""
    latest = {}
    for key, value in entries:
        latest[key] = value
    return latest


kept_change = compact([("Alice", d) for d in changes])["Alice"]
kept_total = compact([("Alice", t) for t in totals])["Alice"]
print("compacted changes give", kept_change)
print("compacted balances give", kept_total)
assert kept_change == changes[-1] == -4  # not a balance at all
assert kept_total == 2

# Retention: only the last three blocks are left, so replay from the start is no longer possible.
tail = MAIN[-3:]
partial = {}
for pay in tail:
    apply(partial, pay)
assert partial != replay(MAIN) and min(partial.values()) < 0
# A snapshot plus the entries after it is enough.
snapshot = replay(MAIN[:-3])
for pay in tail:
    apply(snapshot, pay)
assert snapshot == replay(MAIN)
print("tail only is wrong; snapshot plus tail matches")
