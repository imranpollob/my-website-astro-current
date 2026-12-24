"""Toy model of Solana slots and commitment levels, for one RPC node and one watcher.

Each slot has at most one block here (real Solana can have more than one candidate per slot).
A node "processes" every block it receives. A block is finalized only if the validators certify
it; otherwise the slot is skipped. A skipped slot becomes known once a later slot is finalized.
The get_block answers follow Agave's check (rpc/src/rpc.rs, check_blockstore_root, v4.3.2):
not available while the slot is not below the newest finalized slot, skipped after that.
"""
from dataclasses import dataclass, field

NOT_AVAILABLE = "block not available"   # RPC error -32004
SKIPPED = "slot skipped"                # RPC error -32007


@dataclass
class Slot:
    number: int
    made: bool = True            # the leader produced a block
    certified: bool = True       # validators certified it
    deposits: tuple = ()         # (user, amount)

    @property
    def final(self):
        return self.made and self.certified


@dataclass
class Block:
    slot: int
    height: int
    parent_slot: int
    deposits: tuple


def chain(slots, first_height, parent_of_first):
    """The finalized blocks, keyed by slot. Height counts blocks, not slots."""
    blocks, parent, height = {}, parent_of_first, first_height
    for s in slots:
        if s.final:
            blocks[s.number] = Block(s.number, height, parent, s.deposits)
            parent, height = s.number, height + 1
    return blocks


def get_block(blocks, newest_final, slot):
    """What a finalized getBlock answers when the newest finalized slot is newest_final."""
    if slot in blocks and slot <= newest_final:
        return blocks[slot]
    if slot >= newest_final:
        return NOT_AVAILABLE
    return SKIPPED


@dataclass
class Exchange:
    """One row per deposit. pending at processed, then credited or dropped."""
    credit_at: str                                  # "processed" or "finalized"
    balance: dict = field(default_factory=dict)
    rows: dict = field(default_factory=dict)        # key -> status
    reversals: list = field(default_factory=list)

    def processed(self, key, user, amount):
        self.rows[key] = "pending"
        if self.credit_at == "processed":
            self.rows[key] = "credited"
            self.balance[user] = self.balance.get(user, 0) + amount

    def finalized(self, key, user, amount):
        if self.rows.get(key) != "credited":
            self.rows[key] = "credited"
            self.balance[user] = self.balance.get(user, 0) + amount

    def skipped(self, key, user, amount):
        if self.rows.get(key) == "credited":
            self.reversals.append((key, user, amount))
        self.rows[key] = "dropped"
