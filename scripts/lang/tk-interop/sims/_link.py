"""Toy model: a fund token on two ledgers, and a keeper that locks on one and mints on the other.

Labelled a toy everywhere it is used. No real chain, bank or product is modelled.
"""


class Refused(Exception):
    pass


class Ledger:
    """One ledger's copy of the fund token. `allowed` is None for a token with no transfer rules."""

    def __init__(self, name, allowed=None):
        self.name = name
        self.allowed = None if allowed is None else set(allowed)
        self.frozen = set()
        self.bal = {}

    def of(self, who):
        return self.bal.get(who, 0)

    def supply(self):
        return sum(self.bal.values())

    def mint(self, to, n):
        self._may_receive(to)
        self.bal[to] = self.of(to) + n

    def burn(self, who, n):
        if self.of(who) < n:
            raise Refused("not enough units")
        self.bal[who] = self.of(who) - n

    def _may_receive(self, to):
        if self.allowed is not None and to not in self.allowed:
            raise Refused("receiver is not approved")

    def transfer(self, frm, to, n):
        if frm in self.frozen or to in self.frozen:
            raise Refused("wallet is frozen")
        if self.of(frm) < n:
            raise Refused("not enough units")
        self._may_receive(to)
        self.bal[frm] -= n
        self.bal[to] = self.of(to) + n


class Link:
    """A trusted keeper: locks units on the home ledger, mints copies on the public one."""

    VAULT = "vault"

    def __init__(self, home, public, check_ids=True):
        self.home, self.public, self.check_ids = home, public, check_ids
        self.used = set()

    def locked(self):
        return self.home.of(self.VAULT)

    def copies(self):
        return self.public.supply()

    def lock(self, who, n, msg_id):
        self.home.transfer(who, self.VAULT, n)
        return ("mint", who, n, msg_id)

    def burn(self, who, n, msg_id):
        self.public.burn(who, n)
        return ("unlock", who, n, msg_id)

    def deliver(self, msg):
        kind, who, n, msg_id = msg
        if self.check_ids:
            if msg_id in self.used:
                raise Refused("message already used")
            self.used.add(msg_id)
        if kind == "mint":
            self.public.mint(who, n)
        else:
            self.home.transfer(self.VAULT, who, n)


def bank_ledger(*approved):
    home = Ledger("Bank A ledger", allowed=("alice", Link.VAULT) + approved)
    home.bal["alice"] = 100
    return home
