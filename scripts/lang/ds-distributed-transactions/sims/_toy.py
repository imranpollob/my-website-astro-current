"""A toy exchange and a toy chain. Nothing here is a real database, node or client. No reorgs.

The exchange keeps a hold and an outbox row, written in one transaction. A relay sends the row's signed
transaction. The chain keeps a pool of pending transactions and runs at most one per nonce. The service
can crash between any two steps, and everything it knew only in memory is lost.
"""
import random

P_CRASH = 0.10        # the service dies before a step
P_INCLUDE = 0.30      # a pending transaction lands in this block
P_DROP = 0.12         # a node forgets a pending transaction
P_ECHO = 0.03         # someone else who still has the bytes sends a dropped one again
P_REVERT = 0.05       # a landed transaction fails
FINAL_AFTER = 2       # blocks on top, in this toy
TIMEOUT = 8           # blocks of silence before an impatient service gives up
CANCEL_AFTER = 12     # blocks before the service may replace a quiet payment with a cancel
P_CANCEL = 0.10


class Crash(Exception):
    pass


class Chain:
    def __init__(self, rng):
        self.rng = rng
        self.block = 0
        self.pool = {}      # transaction id -> (nonce, kind)
        self.used = {}      # nonce -> (transaction id, kind, succeeded, block)
        self.paid = 0       # how many times Alice's coins went out

    def send(self, tx):
        txid, nonce, kind = tx
        if nonce not in self.used:
            self.pool[txid] = (nonce, kind)

    def tick(self, seen):
        """One block. seen is every transaction ever broadcast."""
        self.block += 1
        for tx in seen:
            if tx[0] not in self.pool and tx[1] not in self.used and self.rng.random() < P_ECHO:
                self.send(tx)
        for txid, (nonce, kind) in list(self.pool.items()):
            if nonce in self.used:
                del self.pool[txid]
            elif self.rng.random() < P_INCLUDE:
                ok = kind == "cancel" or self.rng.random() >= P_REVERT
                self.used[nonce] = (txid, kind, ok, self.block)
                self.paid += 1 if (ok and kind == "pay") else 0
                del self.pool[txid]
            elif self.rng.random() < P_DROP:
                del self.pool[txid]

    def final(self, nonce):
        hit = self.used.get(nonce)
        return hit if hit and self.block - hit[3] >= FINAL_AFTER else None


def one_withdrawal(rng, design, blocks=400):
    """design: "saga", "timeout" (release after silence) or "fresh" (sign a new nonce on every send)."""
    chain = Chain(rng)
    seen = []                                   # every transaction that ever left the service
    db = {"state": "held", "tx": None, "sent": False, "nonce": 7, "since": 0}
    sends = 0

    def step():
        if rng.random() < P_CRASH:
            raise Crash

    def publish(tx):
        nonlocal sends
        sends += 1
        seen.append(tx)
        chain.send(tx)

    def new_tx(kind):
        return (f"{kind}-{db['nonce']}", db["nonce"], kind)

    for _ in range(blocks):
        try:
            if db["state"] == "held" and not db["sent"]:
                step()
                if design == "fresh":
                    tx = new_tx("pay")          # not saved before it leaves
                    db["nonce"] += 1            # but the counter has moved on
                    publish(tx)
                    step()                      # a crash here forgets that it went out
                    db["tx"] = tx
                    db["sent"] = True
                else:
                    if db["tx"] is None:
                        db["tx"] = new_tx("pay")    # sign once and save
                    step()
                    publish(db["tx"])
                    step()                          # a crash here sends the same bytes again
                    db["sent"] = True
            chain.tick(seen)
            if db["state"] == "held":
                step()
                landed = [chain.final(n) for n in {t[1] for t in seen}]
                landed = [x for x in landed if x]
                if landed:
                    _, kind, ok, _ = sorted(landed, key=lambda x: x[3])[0]
                    db["state"] = "settled" if (ok and kind == "pay") else "released"
                    continue
                db["since"] += 1
                if design == "timeout" and db["since"] >= TIMEOUT:
                    db["state"] = "released"
                    continue
                if db["sent"] and db["since"] >= CANCEL_AFTER and rng.random() < P_CANCEL:
                    publish(new_tx("cancel"))       # same nonce, pays nothing to Alice
                elif db["sent"] and db["since"] % 4 == 0:
                    publish(db["tx"])               # the very same bytes
        except Crash:
            pass
    return db["state"], chain.paid, sends


def many(design, n=10_000, seed=7):
    rng = random.Random(seed)
    out = {"settled": 0, "released": 0, "held": 0, "paid twice or more": 0, "paid and released": 0, "resent": 0}
    for _ in range(n):
        state, paid, sends = one_withdrawal(rng, design)
        out[state] += 1
        out["paid twice or more"] += paid >= 2
        out["paid and released"] += state == "released" and paid >= 1
        out["resent"] += sends >= 2
        if design == "saga":
            assert state in ("settled", "released"), state
            assert paid == (1 if state == "settled" else 0), (state, paid)
    return out
