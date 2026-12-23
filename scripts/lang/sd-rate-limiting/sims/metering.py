"""Billing from usage events that can be sent twice and can arrive late."""
import random

rng = random.Random(7)
TRUE = {"alice": 1000, "bob": 600}
CLOSE, GRACE = 3600, 300  # seconds: the period ends, and the bill stays open a while for late events

events = []  # (arrives at, event id, customer)
resent = {}
for who in sorted(TRUE):
    for i in range(TRUE[who]):
        made = i * CLOSE // TRUE[who]
        eid = f"{who}-{i:04d}"
        events.append((made + rng.randrange(0, 5), eid, who))
        if i % 20 == 7:  # the sender did not hear back, so it sends the same event again
            events.append((made + rng.randrange(5, GRACE), eid, who))
            resent[who] = resent.get(who, 0) + 1
events.sort()


def bill(evs, closes_at, dedupe):
    seen, total = set(), {w: 0 for w in TRUE}
    for at, eid, who in evs:
        if at > closes_at or (dedupe and eid in seen):
            continue
        seen.add(eid)
        total[who] += 1
    return total


naive = bill(events, CLOSE + GRACE, False)
right = bill(events, CLOSE + GRACE, True)
print(f"alice made {TRUE['alice']} calls, {resent['alice']} events sent twice")
print(f"bob made {TRUE['bob']} calls, {resent['bob']} events sent twice")
print(f"add every event: alice {naive['alice']} bob {naive['bob']}")
print(f"skip seen ids: alice {right['alice']} bob {right['bob']}")
assert right == TRUE and naive == {w: TRUE[w] + resent[w] for w in TRUE} and naive["alice"] == 1050

# One event held up past the grace period misses the bill.
late = [(CLOSE + GRACE + 1, eid, who) if eid == "alice-0500" else (at, eid, who) for at, eid, who in events]
missed = TRUE["alice"] - bill(late, CLOSE + GRACE, True)["alice"]
print(f"one event after the bill closes: alice is billed {missed} short")
assert missed == 1
