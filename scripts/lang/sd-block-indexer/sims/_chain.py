"""A toy node and a toy indexer. Not a real chain: hashes are SHA-256 of the block's text."""
import hashlib
import json
import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class Block:
    number: int
    parent: str
    txs: tuple          # ((sender, receiver, amount), ...)
    hash: str


def block(number, parent, txs, salt=""):
    text = json.dumps([number, parent, list(txs), salt])
    return Block(number, parent, tuple(tuple(t) for t in txs), hashlib.sha256(text.encode()).hexdigest())


class Node:
    """Keeps every block it has seen, by hash, and one canonical chain."""

    def __init__(self, genesis):
        self.chain = [genesis]
        self.known = {genesis.hash: genesis}

    @property
    def head(self):
        return self.chain[-1]

    def add(self, txs, salt=""):
        b = block(self.head.number + 1, self.head.hash, txs, salt)
        self.chain.append(b)
        self.known[b.hash] = b
        return b

    def drop(self, depth):
        gone, self.chain = self.chain[-depth:], self.chain[:-depth]
        return gone

    def at(self, number):
        return self.chain[number - self.chain[0].number]

    def by_hash(self, h):
        return self.known[h]

    def logs_by_hash(self, h):
        return list(self.known[h].txs)

    def logs_by_number(self, number):
        return list(self.at(number).txs)


def rows_of(b):
    return [(b.hash, i, b.number, *t) for i, t in enumerate(b.txs)]


def rebuild(chain):
    """The right answer, built from scratch from the canonical chain."""
    return sorted(r for b in chain for r in rows_of(b))


class Crash(Exception):
    pass


class Indexer:
    """Stores each block's hash and parent hash; rows are keyed by (block hash, log position)."""

    def __init__(self, start):
        self.db = sqlite3.connect(":memory:")
        self.db.executescript("""
          CREATE TABLE blocks(number INTEGER PRIMARY KEY, hash TEXT, parent TEXT);
          CREATE TABLE transfers(block_hash TEXT, log_index INTEGER, number INTEGER,
                                 src TEXT, dst TEXT, amount INTEGER, PRIMARY KEY(block_hash, log_index));
          CREATE TABLE changes(pos INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, number INTEGER, hash TEXT, rows TEXT);
        """)
        with self.db:
            self._add(start)

    def head(self):
        return self.db.execute("SELECT number, hash FROM blocks ORDER BY number DESC LIMIT 1").fetchone()

    def rows(self):
        return sorted(self.db.execute("SELECT block_hash, log_index, number, src, dst, amount FROM transfers"))

    def has(self, h):
        return self.db.execute("SELECT 1 FROM blocks WHERE hash=?", (h,)).fetchone() is not None

    def insert_rows(self, rows):
        self.db.executemany("INSERT OR IGNORE INTO transfers VALUES (?,?,?,?,?,?)", rows)

    def _add(self, b):
        self.db.execute("INSERT INTO blocks VALUES (?,?,?)", (b.number, b.hash, b.parent))
        self.insert_rows(rows_of(b))
        self.db.execute("INSERT INTO changes(kind, number, hash, rows) VALUES ('add',?,?,?)", (b.number, b.hash, json.dumps(rows_of(b))))

    def _undo(self, number, h):
        rows = self.db.execute("SELECT * FROM transfers WHERE block_hash=?", (h,)).fetchall()
        self.db.execute("DELETE FROM transfers WHERE block_hash=?", (h,))
        self.db.execute("DELETE FROM blocks WHERE number=?", (number,))
        self.db.execute("INSERT INTO changes(kind, number, hash, rows) VALUES ('undo',?,?,?)", (number, h, json.dumps(rows)))

    def on_head(self, header, node, crash=False):
        """Returns (number of blocks undone, numbers of blocks added). One database transaction."""
        if self.has(header.hash) and header.hash == self.head()[1]:
            return 0, []
        with self.db:
            path, b = [], header
            while not self.has(b.hash):              # walk back by parent hash
                path.append(b)
                b = node.by_hash(b.parent)
            gone = self.db.execute("SELECT number, hash FROM blocks WHERE number>? ORDER BY number DESC",
                                   (b.number,)).fetchall()
            for number, h in gone:                   # undo, newest first
                self._undo(number, h)
            for new in reversed(path):               # apply, oldest first
                self._add(new)
            if crash:
                raise Crash()
        return len(gone), [p.number for p in reversed(path)]

    def changes(self, after=0):
        return [(p, k, n, json.loads(r)) for p, k, n, r in
                self.db.execute("SELECT pos, kind, number, rows FROM changes WHERE pos>? ORDER BY pos", (after,))]


class Naive:
    """Remembers only the last block number and never undoes."""

    def __init__(self, start):
        self.last = start.number
        self.table = rows_of(start)

    def on_head(self, header, node):
        for n in range(self.last + 1, header.number + 1):
            self.table += rows_of(node.at(n))
            self.last = n


def wrong_rows(rows, chain, since=0):
    """Compare by what a user sees (block number, sender, receiver, amount): (ghost, missing)."""
    from collections import Counter
    have = Counter((r[2], *r[3:]) for r in rows if r[2] >= since)
    want = Counter((r[2], *r[3:]) for r in rebuild(chain) if r[2] >= since)
    return sorted((have - want).elements()), sorted((want - have).elements())
