"""The retry storm: 1000 wallets, a toy provider, three retry rules."""
from _toy import BREAKS_AT, CAP, CAPACITY, CLIENTS, HORIZON, OUTAGE, TRIES, storm

print("wallets", CLIENTS, "capacity", CAPACITY, "breaks above", BREAKS_AT, "outage seconds", OUTAGE, "watched seconds", HORIZON, "cap", CAP)
for kind in ("fixed", "backoff", "jitter"):
    load, served, done, _ = storm(kind)
    after = load[OUTAGE:]
    last = max((t for t, s in enumerate(served) if s), default=None)
    print(kind, "served", done, "requests", sum(load), "peak after recovery", max(after), "last served at", last)
    print(kind, "load", " ".join(map(str, load[:46])))

assert storm("fixed")[2] == 0
assert storm("backoff")[2] == 0
assert storm("jitter")[2] == CLIENTS
assert all(storm("jitter", seed=s)[2] == CLIENTS for s in range(50))

for kind in ("fixed", "jitter"):
    load, _, done, gave = storm(kind, tries=TRIES)
    print(kind, "with", TRIES, "tries: requests", sum(load), "served", done, "gave up", gave)
