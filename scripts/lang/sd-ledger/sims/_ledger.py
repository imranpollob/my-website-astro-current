"""A toy double-entry ledger. Plus means money into an account, minus means money out.

Entries are only ever appended. A pending transaction (a hold) is later posted or cancelled by
appending a status record, never by editing. The cached balances are a shortcut over the entries.
"""


class Refused(Exception):
    pass


class Ledger:
    def __init__(self):
        self.entries = []      # (txn, account, amount)
        self.pending = []      # txns that started as holds
        self.status = []       # (txn, "posted" or "cancelled"), appended when a hold ends
        self.cached = {}       # account -> posted balance
        self.keys = {}         # idempotency key -> (txn, lines)
        self.count = 0

    def state(self, txn):
        for t, s in self.status:
            if t == txn:
                return s
        return "pending" if txn in self.pending else "posted"

    def post(self, lines, key=None, hold=False):
        lines = tuple(lines)
        if key is not None and key in self.keys:
            txn, first = self.keys[key]
            if first != lines:
                raise Refused("same key, different lines")
            return txn
        if sum(amount for _, amount in lines) != 0:
            raise Refused("entries must sum to zero")
        self.count += 1
        txn = self.count
        self.entries += [(txn, account, amount) for account, amount in lines]
        if hold:
            self.pending.append(txn)
        else:
            self._apply(txn)
        if key is not None:
            self.keys[key] = (txn, lines)
        return txn

    def finish(self, txn, how):
        assert self.state(txn) == "pending"
        self.status.append((txn, how))
        if how == "posted":
            self._apply(txn)

    def _apply(self, txn):
        for t, account, amount in self.entries:
            if t == txn:
                self.cached[account] = self.cached.get(account, 0) + amount

    def rebuild(self):
        """Posted balances from the entries alone."""
        out = {}
        for txn, account, amount in self.entries:
            if self.state(txn) == "posted":
                out[account] = out.get(account, 0) + amount
        return out

    def available(self, account):
        """Posted balance, less money already held for going out."""
        held = sum(-amount for txn, acc, amount in self.entries
                   if acc == account and amount < 0 and self.state(txn) == "pending")
        return self.cached.get(account, 0) - held
