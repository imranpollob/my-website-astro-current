"""Toy: 2,000 payments whose webhooks come repeated and out of order. Naive overwrite versus forward only."""
import random

from _pay import Guarded, Naive, legal

PAYMENTS = 2000
LIVES = [
    (("authorized", "captured", "settled"), 80),
    (("authorized", "captured", "settled", "refunded"), 8),
    (("authorized", "canceled"), 12),
]

rng = random.Random(7)


def deliveries(life):
    """Each event gets a random delay; some are delivered twice."""
    out = []
    for step, state in enumerate(life):
        sent = step * 10.0
        out.append((sent + rng.expovariate(1 / 6.0), f"evt{step}", state))
        if rng.random() < 0.15:
            out.append((sent + 10 + rng.expovariate(1 / 30.0), f"evt{step}", state))
    return [(i, s) for _, i, s in sorted(out)]


wrong_naive = wrong_guarded = illegal_naive = illegal_guarded = captures_twice = 0
paid_cancelled = 0
messages = repeats = 0
for _ in range(PAYMENTS):
    life = rng.choices([l for l, _ in LIVES], [w for _, w in LIVES])[0]
    feed = deliveries(life)
    messages += len(feed)
    repeats += len(feed) - len(life)
    naive, guarded = Naive(), Guarded()
    for event_id, state in feed:
        naive.apply(event_id, state)
        guarded.apply(event_id, state)
    wrong_naive += naive.state != life[-1]
    wrong_guarded += guarded.state != life[-1]
    illegal_naive += not legal(naive.history)
    illegal_guarded += not legal(guarded.history)
    captures_twice += guarded.history.count("captured") > 1
    # a cleanup job that cancels orders still not captured would cancel these paid ones
    paid_cancelled += "captured" in life and naive.state == "authorized"

assert wrong_guarded == 0, "forward only must end every payment in its true state"
assert illegal_guarded == 0
assert captures_twice == 0
assert wrong_naive > 0 and illegal_naive > 0 and paid_cancelled > 0

print(f"payments {PAYMENTS}")
print(f"messages {messages}, of which repeats {repeats}")
print(f"overwrite: wrong final state {wrong_naive}, illegal moves in {illegal_naive}")
print(f"overwrite: paid but still marked authorized {paid_cancelled}")
print(f"forward only: wrong final state {wrong_guarded}, illegal moves in {illegal_guarded}, captured twice {captures_twice}")

# the cases the cards walk through
p = Guarded()
assert p.apply("a", "authorized") == "moved" and p.apply("b", "captured") == "moved"
assert p.apply("late", "authorized") == "ignored" and p.state == "captured"
print(f"late authorized after captured: ignored, state {p.state}")
q = Guarded()
assert q.apply("b", "captured") == "moved" and q.state == "captured"
assert q.history == ["created", "authorized", "captured"]
assert q.apply("a", "authorized") == "ignored"
print(f"captured first: history {' '.join(q.history)}, older authorized ignored")
n = Naive()
n.apply("a", "authorized")
n.apply("b", "captured")
n.apply("late", "authorized")
assert n.state == "authorized"
print(f"overwrite, same three messages: state {n.state}")
