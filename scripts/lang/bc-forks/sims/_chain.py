"""A toy node: it follows the branch with the most work, keeps the first one it heard on a tie,
and moves payments between blocks and its mempool when it switches. Every block is one unit of work."""
import hashlib


class Tx:
    def __init__(self, who, to, amount, coin):
        self.who, self.to, self.amount, self.coin = who, to, amount, coin   # coin: the money it spends

    def __str__(self):
        return f"{self.who} pays {self.to} {self.amount}"


class Block:
    def __init__(self, parent, txs):
        self.parent, self.txs = parent, list(txs)
        self.height = parent.height + 1 if parent else 5      # the story starts at height 5
        data = (parent.hash if parent else "") + ";".join(f"{t} from {t.coin}" for t in self.txs)
        self.hash = hashlib.sha256(hashlib.sha256(data.encode()).digest()).hexdigest()[:4]


def branch(tip):
    out = []
    while tip:
        out.append(tip)
        tip = tip.parent
    return out[::-1]


class Node:
    def __init__(self, start, mempool=()):
        self.tip, self.mempool, self.log = start, list(mempool), []

    def receive(self, block):
        if block.height <= self.tip.height:          # not more work: keep what we heard first
            self.log.append(("keep", block))
            return
        old, new = branch(self.tip), branch(block)
        fork = 0
        while fork < min(len(old), len(new)) and old[fork] is new[fork]:
            fork += 1
        returned = []
        for b in reversed(old[fork:]):               # undo stale blocks, newest first
            self.log.append(("disconnect", b))
            returned = b.txs + returned
        for b in new[fork:]:
            self.log.append(("connect", b))
        self.tip = block
        confirmed = [t for b in new for t in b.txs]
        spent = [t.coin for t in confirmed]
        self.mempool = [t for t in returned + self.mempool if t.coin not in spent]
        self.dropped = [t for t in returned if t.coin in spent and str(t) not in map(str, confirmed)]

    def confirmations(self, payment):
        for b in branch(self.tip):
            if str(payment) in map(str, b.txs):
                return self.tip.height - b.height + 1
        return 0
