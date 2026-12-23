"""Toy models shared by this short's sims and figures. Nothing here is a real client or node."""
import random


class Server:
    """A toy points server. With a key, it saves each result and gives it back for a repeat."""

    def __init__(self):
        self.points = 0
        self.saved = {}

    def add(self, n, key=None):
        if key is not None and key in self.saved:
            return self.saved[key]
        self.points += n
        if key is not None:
            self.saved[key] = self.points
        return self.points

    def set(self, n):
        self.points = n
        return self.points


class Chain:
    """A toy account chain: one hot wallet, a waiting pool and mined transactions.

    A transaction is (nonce, amount). Only one transaction per nonce ever runs. A copy of a waiting
    one is answered "already known", a copy of a mined one "nonce too low" (Geth's error texts).
    """

    def __init__(self, nonce):
        self.next_nonce = nonce
        self.pool = {}
        self.bob = 0

    def send(self, tx):
        nonce, _ = tx
        if nonce < self.next_nonce:
            return "nonce too low"
        if self.pool.get(nonce) == tx:
            return "already known"
        assert nonce not in self.pool, "a different transaction at a waiting nonce is a replacement"
        self.pool[nonce] = tx
        return "accepted"

    def mine(self):
        while self.next_nonce in self.pool:
            _, amount = self.pool.pop(self.next_nonce)
            self.bob += amount
            self.next_nonce += 1


def withdrawals(count, loss, resend_same, seed):
    """count one-ether withdrawals. Every send arrives; a reply is lost with probability loss.
    The sender retries until it hears a reply. Returns (ether Bob got, replies lost)."""
    rng = random.Random(seed)
    chain = Chain(0)
    used = 0
    lost = 0
    for _ in range(count):
        tx = (used, 1)
        used += 1
        while True:
            chain.send(tx)
            if rng.random() < 0.5:
                chain.mine()
            if rng.random() >= loss:
                break
            lost += 1
            if not resend_same:
                tx = (used, 1)
                used += 1
    chain.mine()
    return chain.bob, lost


class Coins:
    """A toy unspent-output set. A transaction names the coins it spends; each coin is spent once."""

    def __init__(self, coins):
        self.unspent = dict(coins)
        self.bob = 0

    def spend(self, inputs, pay):
        if any(i not in self.unspent for i in inputs):
            return "rejected"
        assert sum(self.unspent[i] for i in inputs) >= pay
        for i in inputs:
            del self.unspent[i]
        self.bob += pay
        return "accepted"


# ---- the retry storm ----
CLIENTS = 1000          # wallets that all lost the provider at the same moment
CAPACITY = 100          # requests a second the toy provider can serve
BREAKS_AT = 200         # more than this in one second and it serves nobody
OUTAGE = 10             # seconds it is down
HORIZON = 120
BASE, CAP = 1, 32       # seconds, for the backoff
TRIES = 10


def storm(kind, seed=7, tries=None, horizon=HORIZON):
    """Arrivals per second, and served counts, for one retry rule.
    kind: "fixed" (retry every second), "backoff" (double the wait, capped), "jitter" (full jitter:
    a random wait from zero to the capped backoff). Every client first calls at second 0."""
    rng = random.Random(seed)
    due = {0: list(range(CLIENTS))}
    attempts = [0] * CLIENTS
    load, served, done, gave_up = [], [], 0, 0
    for t in range(horizon):
        here = due.pop(t, [])
        load.append(len(here))
        if t < OUTAGE or len(here) > BREAKS_AT:
            ok = []
        else:
            ok = here[:CAPACITY]
        served.append(len(ok))
        done += len(ok)
        for c in here[len(ok):]:
            attempts[c] += 1
            if tries is not None and attempts[c] >= tries:
                gave_up += 1
                continue
            back = min(CAP, BASE * 2 ** (attempts[c] - 1))
            if kind == "fixed":
                wait = BASE
            elif kind == "backoff":
                wait = back
            else:
                wait = max(1, int(rng.uniform(0, back)) + 1)
            due.setdefault(t + wait, []).append(c)
    return load, served, done, gave_up
