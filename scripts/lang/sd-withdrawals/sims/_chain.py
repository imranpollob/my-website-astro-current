"""A toy account chain and mempool. Rules modelled, each from a fetched source:
a transaction runs only when its nonce equals the account's next nonce (Ethereum Yellow Paper);
it must offer at least the base fee (EIP-1559); a same-nonce replacement must raise both the fee cap
and the tip by geth's default price bump; the same transaction sent again is 'already known' (geth).
Transactions are named by their fields, not by real hashes."""
from dataclasses import dataclass

from _facts import GETH_PRICE_BUMP


@dataclass(frozen=True)
class Tx:
    nonce: int
    wid: str        # which withdrawal ("cancel" for a zero-value self send)
    amount: int
    max_fee: int    # gwei
    tip: int        # gwei


class Chain:
    def __init__(self, next_nonce=0):
        self.next_nonce = next_nonce
        self.pool = {}          # nonce -> Tx
        self.included = []      # (block number, Tx), in order
        self.height = 0

    def submit(self, tx):
        if tx.nonce < self.next_nonce:
            return "nonce too low"
        old = self.pool.get(tx.nonce)
        if old == tx:
            return "already known"
        if old is not None:
            bump = 100 + GETH_PRICE_BUMP
            if not (tx.max_fee > old.max_fee and tx.tip > old.tip
                    and tx.max_fee * 100 >= old.max_fee * bump and tx.tip * 100 >= old.tip * bump):
                return "replacement underpriced"
        self.pool[tx.nonce] = tx
        return "ok"

    def mine(self, base_fee):
        """One block: take pooled transactions in nonce order while they can pay the base fee."""
        self.height += 1
        took = []
        while self.next_nonce in self.pool and self.pool[self.next_nonce].max_fee >= base_fee:
            tx = self.pool.pop(self.next_nonce)
            self.included.append((self.height, tx))
            took.append(tx)
            self.next_nonce += 1
        return took

    def paid(self, wid):
        return sum(t.amount for _, t in self.included if t.wid == wid)
