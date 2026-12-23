"""The traps: a forgotten change output, a replayed payment, and the order of nonces."""
from _ledger import (ACCOUNTS, CHAIN_HOME, CHAIN_OTHER, FORGOT_CHANGE, NOTES, ORDER_ARRIVALS, ORDER_EXPECTS, PAY_BOB,
                     SEND_BOB, SEND_CAROL, Rejected, coins, run_in_order, spend,
                     transfer, why_rejected)

# No change output: everything the outputs leave over is fee.
_, fee = spend(NOTES, FORGOT_CHANGE)
print("forgot change: fee", coins(fee))
assert fee == 20

# Unspent outputs: the same transaction cannot run twice, its note is gone.
after, _ = spend(NOTES, PAY_BOB)
print("notes, replay:", why_rejected(spend, after, PAY_BOB))
# Nor can Alice pay someone else with the same note (part one's double spend).
again = {"signer": "Alice", "spend": ["five"], "make": {"carol3": ("C1", 30), "change19": ("A4", 19)}}
print("notes, double spend:", why_rejected(spend, after, again))
# And nobody can spend Alice's note without Alice's signature.
print("notes, Mallory:", why_rejected(spend, NOTES, {**PAY_BOB, "signer": "Mallory"}))

# Accounts: a ledger that ignored the nonce would pay Bob again for one signature.
acc = transfer(ACCOUNTS, SEND_BOB)
twice = transfer(acc, SEND_BOB, check_nonce=False)
print("accounts without a nonce check, replay: Bob", coins(twice["Bob"][0]), "Alice", coins(twice["Alice"][0]))
assert twice["Bob"][0] == 60 and twice["Alice"][0] == 18
print("accounts with it, replay:", why_rejected(transfer, acc, SEND_BOB))

# Nonces also fix the order: number 1 cannot run before number 0.
print("accounts, 1 before 0:", why_rejected(transfer, ACCOUNTS, SEND_CAROL))
done = transfer(transfer(ACCOUNTS, SEND_BOB), SEND_CAROL)
assert done["Alice"][1] == 2

# The order card: Alice's account expects 2, and number 3 is waiting.
ran, expects, waiting = run_in_order(ORDER_EXPECTS, ORDER_ARRIVALS)
print("sent 3 then 2; ran in order", ran, "next expected", expects)
assert ran == [2, 3] and expects == 4 and not waiting

# Two chains, the same address and nonce on both: only a signed chain id stops the copy.
chain_a, chain_b = dict(ACCOUNTS), dict(ACCOUNTS)
assert transfer(chain_a, SEND_BOB)["Bob"] == transfer(chain_b, SEND_BOB)["Bob"] == (30, 0)
print("same signed payment, no chain id: runs on both chains")


def on_chain(chain_id, accounts, tx):
    """A node takes a transaction only if the chain id it signed is its own."""
    if tx["chain"] != chain_id:
        raise Rejected(f"signed for chain {tx['chain']}, this is chain {chain_id}")
    return transfer(accounts, tx)


signed = {**SEND_BOB, "chain": CHAIN_HOME}
assert on_chain(CHAIN_HOME, chain_a, signed)["Bob"] == (30, 0)
print("with chain id, other chain:", why_rejected(on_chain, CHAIN_OTHER, chain_b, signed))
