"""Toy models shared by the ds-leases-fencing sims. Crash and pause faults only: nobody lies."""

LEASE = 10  # toy seconds
LISTEN = 2  # epochs a careful backup stays silent


class LockService:
    """Lends one lease at a time. Every grant carries a token that only goes up."""

    def __init__(self, length=LEASE, first_token=33):
        self.length, self.next_token = length, first_token
        self.holder, self.expires, self.token = None, 0, None

    def acquire(self, who, now):
        """Return a fencing token, or None while somebody else holds the lease."""
        if self.holder is not None and self.holder != who and now < self.expires:
            return None
        self.holder, self.expires = who, now + self.length
        self.token, self.next_token = self.next_token, self.next_token + 1
        return self.token

    def release(self, who):
        if self.holder == who:
            self.holder = None


class Storage:
    """One balance. guard: None, "writes" (check the token on writes) or "all" (reads raise the mark too)."""

    def __init__(self, balance, guard=None):
        self.balance, self.guard, self.seen = balance, guard, 0
        self.accepted = []  # tokens of accepted writes, in order

    def read(self, token):
        if self.guard == "all":
            self.seen = max(self.seen, token)
        return self.balance

    def write(self, token, value):
        if self.guard and token < self.seen:
            return False
        self.seen = max(self.seen, token)
        self.balance = value
        self.accepted.append(token)
        return True


class Signer:
    """A signing record: at most one vote per epoch (the double vote rule only)."""

    def __init__(self):
        self.record, self.refused = {}, 0

    def sign(self, epoch, vote):
        old = self.record.setdefault(epoch, vote)
        if old != vote:
            self.refused += 1
            return False
        return True
