"""Releasing the hold after a timeout loses money. Release only when another transaction at that
nonce is final (here: our own zero-value send to ourselves)."""
from _chain import Chain, Tx

START, AMOUNT = 100, 30
SLOW = Tx(5, "alice", AMOUNT, 12, 1)


def give_back_on_timeout():
    c = Chain(5)
    c.submit(SLOW)
    assert c.mine(16) == []                 # still waiting: looks like a failure
    balance = START                         # the tempting rule: release the hold
    c.mine(10)                              # fees fall, the old transaction runs anyway
    return balance, c.paid("alice")


balance, wallet = give_back_on_timeout()
assert (balance, wallet) == (100, 30) and balance + wallet - START == 30
print(f"release on timeout: balance {balance} wallet {wallet}, exchange lost {balance + wallet - START}")


def cancel(cancel_wins):
    c = Chain(5)
    c.submit(SLOW)
    empty = Tx(5, "cancel", 0, 25, 2)       # send nothing to yourself, same nonce
    if not cancel_wins:
        c.mine(10)                          # the old one is mined before the cancel arrives
    answer = c.submit(empty)
    c.mine(16)
    for _ in range(2):
        c.mine(16)                          # wait for finality (toy: two more blocks)
    ran = [t.wid for _, t in c.included]
    assert len(ran) == 1
    if ran == ["cancel"]:
        assert c.submit(SLOW) == "nonce too low"
        return START, 0, answer
    return START - AMOUNT, c.paid("alice"), answer


for wins in (True, False):
    balance, wallet, answer = cancel(wins)
    assert balance + wallet == START
    print(f"cancel {'wins' if wins else 'loses'}: node says {answer}, balance {balance} wallet {wallet}")
