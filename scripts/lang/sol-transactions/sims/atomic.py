"""Toy ledger (not the Solana runtime): all instructions apply or none, and a memo is only a label."""
from solders.message import Message
from solders.transaction import VersionedTransaction
from solders.hash import Hash
import hashlib

from _common import (ALICE, AMOUNT, BASE_FEE, BLOCKHASH, HOT, SOL, WID, memo, pay, payee)


def run(balances, logs, moves, note):
    """moves: list of (to, amount). Fee first; then every step or none."""
    balances["hot"] -= BASE_FEE
    trial = dict(balances)
    for to, amount in moves:
        if trial["hot"] < amount:
            return False
        trial["hot"] -= amount
        trial[to] = trial.get(to, 0) + amount
    balances.update(trial)
    logs.append(note)
    return True


# Withdrawal that works: transfer and memo land together.
b, logs = {"hot": 100 * SOL}, []
assert run(b, logs, [("alice", AMOUNT)], WID)
assert b == {"hot": 98 * SOL - BASE_FEE, "alice": 2 * SOL} and logs == [WID]
print("withdrawal ok hot", b["hot"], "alice", b["alice"], "logged", logs[0], "fee", BASE_FEE)

# Three payouts, the hot wallet covers only two: nothing is paid, the fee is still taken.
b, logs = {"hot": 5 * SOL}, []
assert not run(b, logs, [("p1", AMOUNT), ("p2", AMOUNT), ("p3", AMOUNT)], "batch-9")
assert b == {"hot": 5 * SOL - BASE_FEE} and logs == []
print("batch of 3 with 5 SOL paid 0 logged 0 hot", b["hot"])

# The same withdrawal ID signed twice with two blockhashes: two transactions, two payments.
other = Hash(hashlib.sha256(b"a later made-up blockhash").digest())
sigs = [VersionedTransaction(Message.new_with_blockhash([pay(ALICE), memo()], HOT.pubkey(), bh), [HOT]).signatures[0]
        for bh in (BLOCKHASH, other)]
assert sigs[0] != sigs[1]
b, logs = {"hot": 100 * SOL}, []
for _ in sigs:
    assert run(b, logs, [("alice", AMOUNT)], WID)
assert b["alice"] == 4 * SOL and logs == [WID, WID]
print("same id twice: signatures differ yes, alice", b["alice"], "memos", len(logs))
