"""A toy wallet backend: a chain with reorgs, an indexer, a balance cache and a notifier.

Toy rules (not a real chain): a block is final once FINAL_DEPTH blocks sit on top of it,
and a reorg never replaces a final block.
"""
import hashlib

FINAL_DEPTH = 3
START = {"alice": 10, "bob": 100, "mallory": 100}


class Block:
    def __init__(self, number, parent, txs, salt=""):
        self.number, self.parent, self.txs = number, parent, tuple(txs)
        self.hash = hashlib.sha256(f"{number}:{parent}:{self.txs}:{salt}".encode()).hexdigest()[:8]


class Chain:
    def __init__(self, first=100):
        self.blocks = [Block(first, "0", [])]

    @property
    def head(self):
        return self.blocks[-1]

    @property
    def finalized(self):
        return self.blocks[max(0, len(self.blocks) - 1 - FINAL_DEPTH)]

    def add(self, txs, salt=""):
        self.blocks.append(Block(self.head.number + 1, self.head.hash, txs, salt))
        return self.head

    def reorg(self, depth, branches, salt):
        """Drop `depth` blocks and add the new branch. Never reaches a final block."""
        assert depth <= FINAL_DEPTH and len(branches) > depth
        del self.blocks[len(self.blocks) - depth:]
        for i, txs in enumerate(branches):
            self.add(txs, f"{salt}-{i}")

    def balance(self, who, block_hash):
        """The node's answer: the balance of `who` after the block with this hash (canonical only)."""
        bal = START.get(who, 0)
        for b in self.blocks:
            for _, src, dst, amt in b.txs:
                bal += amt * (dst == who) - amt * (src == who)
            if b.hash == block_hash:
                return bal
        raise KeyError(block_hash)


class Indexer:
    """Reads each block once, keeps rows by address, and undoes the rows of orphaned blocks."""

    def __init__(self, chain):
        self.blocks = [chain.blocks[0]]
        self.rows = {}  # tx id -> (block number, block hash, src, dst, amount)
        self.reads = 0

    @property
    def head(self):
        return self.blocks[-1]

    def sync(self, chain, upto=None):
        """Follow the chain to block index `upto` (default: its head). Returns added and removed rows."""
        upto = len(chain.blocks) - 1 if upto is None else upto
        added, removed = [], []
        keep = len(self.blocks)
        while keep > len(chain.blocks) or self.blocks[keep - 1].hash != chain.blocks[keep - 1].hash:
            keep -= 1
        for b in self.blocks[keep:]:
            for tx in b.txs:
                removed.append((tx[0], self.rows.pop(tx[0])))
        del self.blocks[keep:]
        for b in chain.blocks[len(self.blocks):upto + 1]:
            self.reads += 1
            self.blocks.append(b)
            for tid, src, dst, amt in b.txs:
                self.rows[tid] = (b.number, b.hash, src, dst, amt)
                added.append((tid, self.rows[tid]))
        return added, removed

    def history_balance(self, who):
        return START.get(who, 0) + sum(a * (d == who) - a * (s == who) for _, _, s, d, a in self.rows.values())


class Cache:
    """Balances kept under (address, block hash), so a replaced block's entry is never asked for again."""

    def __init__(self):
        self.store, self.hits, self.misses = {}, 0, 0

    def balance(self, chain, who, block_hash):
        key = (who, block_hash)
        if key in self.store:
            self.hits += 1
        else:
            self.misses += 1
            self.store[key] = chain.balance(who, block_hash)
        return self.store[key]


class Notifier:
    """One alert per payment to a watched address, at the level that user chose: "pending" (sent when the
    indexer first sees it) or "final" (sent once its block is final)."""

    def __init__(self, choice):
        self.choice, self.sent, self.done = dict(choice), [], set()  # choice: address -> level

    def check(self, indexer, finalized_number):
        for tid, (num, _, _, dst, amt) in sorted(indexer.rows.items()):
            level = self.choice.get(dst)
            if level is None or tid in self.done or (level == "final" and num > finalized_number):
                continue
            self.done.add(tid)
            self.sent.append((tid, level, amt))
