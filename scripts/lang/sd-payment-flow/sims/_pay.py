"""A toy payment state machine. The states are this design's own, not any processor's."""

ALLOWED = {
    "created": ("authorized", "canceled"),
    "authorized": ("captured", "canceled"),
    "captured": ("settled", "refunded"),
    "settled": ("refunded",),
    "canceled": (),
    "refunded": (),
}


def path(now, target):
    """Shortest chain of allowed moves from now to target, or None if there is no way forward."""
    queue = [(now, [])]
    seen = {now}
    while queue:
        state, steps = queue.pop(0)
        if state == target:
            return steps or None
        for nxt in ALLOWED[state]:
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, steps + [nxt]))
    return None


class Guarded:
    """Moves only forward. A repeated or older message changes nothing, and is still answered."""

    def __init__(self):
        self.state = "created"
        self.history = ["created"]
        self.seen = set()

    def apply(self, event_id, target):
        if event_id in self.seen:
            return "repeat"
        self.seen.add(event_id)
        steps = path(self.state, target)
        if steps is None:
            return "ignored"
        self.history += steps
        self.state = target
        return "moved"


class Naive:
    """The first design: write down whatever arrives last."""

    def __init__(self):
        self.state = "created"
        self.history = ["created"]

    def apply(self, event_id, target):
        self.history.append(target)
        self.state = target
        return "moved"


def legal(history):
    return all(b in ALLOWED[a] for a, b in zip(history, history[1:]))
