"""A toy replicated log: one leader, followers that replay its entries in order.

A follower's copy is always a prefix of the log of the leader it follows, so "how far it got"
is just a length. Times are in seconds; nothing here is a measurement of a real database.
"""
from dataclasses import dataclass, field


@dataclass
class Replica:
    name: str
    log: list = field(default_factory=list)
    up: bool = True

    def follow(self, leader, upto):
        """Copy the leader's log up to entry number upto (entries arrive in order)."""
        assert self.log == leader.log[:len(self.log)], (self.name, "diverged from", leader.name)
        self.log = leader.log[:max(len(self.log), upto)]


def balance(log, who):
    """Replay a log into one user's balance."""
    total = 0
    for kind, user, amount, other in log:
        if kind == "deposit" and user == who:
            total += amount
        elif kind == "withdraw" and user == who:
            total -= amount
        elif kind == "trade":
            total += amount if other == who else -amount if user == who else 0
    return total


def most_caught_up(followers):
    return max((f for f in followers if f.up), key=lambda f: len(f.log))


def arrivals(write_times, lag, jitter, rng):
    """When each write reaches a follower. The stream is ordered, so no entry overtakes another."""
    out, last = [], 0.0
    for t in write_times:
        last = max(last, t + lag * (1 + rng.uniform(-jitter, jitter)))
        out.append(last)
    return out
