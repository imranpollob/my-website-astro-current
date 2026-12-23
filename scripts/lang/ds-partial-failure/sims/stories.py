"""Four ways one request can end with no reply. Toy model, made-up times in milliseconds."""
TIMEOUT, ONE_WAY, WORK = 1000, 50, 20


def run(story):
    """Return (what the sender saw by the timeout, whether the server saves the record)."""
    if story == "request lost":
        return "nothing", False
    start = ONE_WAY
    if story == "server slow":
        start += 3000                       # it gets to the request long after the sender stopped waiting
    if story == "crashed before acting":
        return "nothing", False
    saved = True
    reply_at = start + WORK + ONE_WAY
    if story == "reply lost":
        reply_at = None
    seen = "nothing" if reply_at is None or reply_at > TIMEOUT else "reply"
    return seen, saved


STORIES = ["request lost", "server slow", "crashed before acting", "reply lost"]
results = {s: run(s) for s in STORIES}
for s in STORIES:
    seen, saved = results[s]
    print(f"{s}: sender saw {seen}, record saved {'yes' if saved else 'no'}")
assert {r[0] for r in results.values()} == {"nothing"}       # all four look the same
assert sum(r[1] for r in results.values()) == 2              # saved (or will be) in two, never in two
