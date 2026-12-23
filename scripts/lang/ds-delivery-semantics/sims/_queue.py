"""A toy queue and a toy credit service. Nothing here is a real broker or database.

The queue keeps each deposit until the service says done (acknowledges). A crash before that makes the
queue hand it out again. A step is one thing the service does; a crash can land before any step.
"""
import random

# the order of steps in each design. "commit" makes the writes waiting in the database transaction real.
DESIGNS = {
    "done first": ["ack", "credit", "commit"],
    "save first": ["credit", "commit", "ack"],
    "together": ["check", "stamp", "credit", "commit", "ack"],
    "stamp then credit": ["check", "stamp", "commit", "credit", "commit", "ack"],
    "credit then stamp": ["check", "credit", "commit", "stamp", "commit", "ack"],
}


class Run:
    def __init__(self, deposits):
        self.queue = list(deposits)   # (key, coins), oldest first
        self.balance = 0
        self.stamps = set()
        self.deliveries = 0

    def deliver(self, steps, crash_at=None):
        """One delivery of the oldest deposit. crash_at(i) says whether to die before step i."""
        key, coins = self.queue[0]
        self.deliveries += 1
        stamp = coins_waiting = None   # written in the open database transaction, not yet saved
        skip = False
        for i, step in enumerate(steps):
            if crash_at and crash_at(i):
                return "crash"         # the database drops whatever was not committed
            if step == "check":
                skip = key in self.stamps
            elif step == "stamp" and not skip:
                stamp = key
            elif step == "credit" and not skip:
                coins_waiting = coins
            elif step == "commit":
                if stamp is not None:
                    assert stamp not in self.stamps, "the database allows each stamp once"
                    self.stamps.add(stamp)
                self.balance += coins_waiting or 0
                stamp = coins_waiting = None
            elif step == "ack":
                self.queue.pop(0)
        return "skipped" if skip else "done"


def one_crash(design, at, coins=5):
    """One deposit, one crash before step `at`, then no more crashes. Returns the finished run."""
    run, steps = Run([("alice", coins)]), DESIGNS[design]
    first = run.deliver(steps, lambda i: i == at)
    assert first == "crash"
    while run.queue:
        run.deliver(steps)
    return run


def stress(design, deposits, chance, seed):
    """Many one-coin deposits; before every step the service dies with probability `chance`."""
    rng, steps = random.Random(seed), DESIGNS[design]
    paid = {}
    run = Run([(n, 1) for n in range(deposits)])
    crashes = 0
    while run.queue:
        key, before = run.queue[0][0], run.balance
        crashes += run.deliver(steps, lambda i: rng.random() < chance) == "crash"
        paid[key] = paid.get(key, 0) + run.balance - before
    lost = sum(1 for n in range(deposits) if paid[n] == 0)
    twice = sum(1 for n in range(deposits) if paid[n] > 1)
    extra = sum(paid[n] - 1 for n in range(deposits) if paid[n] > 1)
    return {"balance": run.balance, "lost": lost, "twice": twice, "extra": extra,
            "crashes": crashes, "deliveries": run.deliveries}
