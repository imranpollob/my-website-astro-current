"""A toy chain (real SHA-256 parent links, toy transactions) and a deposit ledger that follows it."""
import hashlib


def h(text):
    return hashlib.sha256(text.encode()).hexdigest()


class Tx:
    def __init__(self, sender, to, amount, coin):
        self.sender, self.to, self.amount, self.coin = sender, to, amount, coin   # coin: what is spent
        self.id = h(f"{sender}|{to}|{amount}|{coin}")[:4]


class Block:
    def __init__(self, parent, height, txs, miner):
        self.parent = parent.hash if parent else "0000"
        self.height, self.txs = height, list(txs)
        self.hash = h(f"{self.parent}|{height}|{miner}|{','.join(t.id for t in txs)}")[:4]


def branch(base, specs, miner):
    """Blocks on top of `base`, one per list of transactions in `specs`."""
    out, parent = [], base
    for txs in specs:
        parent = Block(parent, parent.height + 1, txs, miner)
        out.append(parent)
    return out


class Exchange:
    """Watches one chain. Pending deposits become credits after `need` confirmations.

    Rows are keyed by transaction id, never by block, so a payment mined again after a reorg
    is the same row.
    """

    def __init__(self, start, address, need):
        self.chain, self.address, self.need = [start], address, need
        self.rows = {}           # txid -> dict(amount, block, state)
        self.log = []

    def add(self, block):
        """Takes the next block. A parent mismatch means the chain changed underneath: walk back."""
        if block.parent != self.chain[-1].hash:
            raise ValueError("parent mismatch")
        self.chain.append(block)
        for tx in block.txs:
            if tx.to == self.address:
                row = self.rows.setdefault(tx.id, dict(amount=tx.amount, state="pending", block=block.hash, credited=0))
                row["block"] = block.hash
                if row["state"] != "credited":
                    row["state"] = "pending"
        self._count()

    def follow(self, new_blocks):
        """Switches to another branch: pop until a new block's parent is our tip, then replay."""
        parents = {b.parent for b in new_blocks}
        removed = []
        while self.chain[-1].hash not in parents:
            removed.append(self.chain.pop())
        for block in removed:
            for tx in block.txs:
                row = self.rows.get(tx.id)
                if row and row["block"] == block.hash:
                    if row["state"] == "credited":
                        self.log.append(("reversed credit", tx.id, row["amount"]))
                        row["state"] = "reversed"
                    else:
                        self.log.append(("removed pending", tx.id, row["amount"]))
                        row["state"] = "removed"
        start = next(i for i, b in enumerate(new_blocks) if b.parent == self.chain[-1].hash)
        for block in new_blocks[start:]:
            self.add(block)
        return removed

    def confirmations(self, txid):
        for i, block in enumerate(self.chain):
            if any(t.id == txid for t in block.txs):
                return len(self.chain) - i
        return 0

    def _count(self):
        for txid, row in self.rows.items():
            if row["state"] == "pending" and self.confirmations(txid) >= self.need:
                row["state"] = "credited"
                row["credited"] += 1
                self.log.append(("credited", txid, row["amount"]))

    def balance(self):
        return sum(r["amount"] for r in self.rows.values() if r["state"] == "credited")
