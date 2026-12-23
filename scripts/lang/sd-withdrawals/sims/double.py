"""The first design: on a timeout, build a fresh transaction with the next nonce. It can pay twice.
The fix: save the signed transaction first, and resend those same bytes."""
import random

from _chain import Chain, Tx

AMOUNT = 30


def first_design(lost):
    """lost: 'reply' (the node took it) or 'request' (it never arrived)."""
    c = Chain(5)
    first = Tx(5, "alice", AMOUNT, 20, 2)
    if lost == "reply":
        assert c.submit(first) == "ok"
    second = Tx(c.next_nonce + len(c.pool), "alice", AMOUNT, 20, 2)     # "what is my next nonce?"
    assert c.submit(second) == "ok"
    c.mine(10)
    return c


def save_first(lost):
    c = Chain(5)
    saved = Tx(5, "alice", AMOUNT, 20, 2)        # written to the record before any send
    if lost == "reply":
        assert c.submit(saved) == "ok"
    answer = c.submit(saved)                     # the retry: the very same bytes
    c.mine(10)
    assert c.submit(saved) == "nonce too low"    # and after it lands, a late copy does nothing
    return c, answer


c = first_design("reply")
assert c.paid("alice") == 2 * AMOUNT and [t.nonce for _, t in c.included] == [5, 6]
print(f"first design, reply lost: nonces {' '.join(str(t.nonce) for _, t in c.included)} paid {c.paid('alice')}")
assert first_design("request").paid("alice") == AMOUNT
print(f"first design, request lost: paid {first_design('request').paid('alice')}")

c, answer = save_first("reply")
assert answer == "already known" and c.paid("alice") == AMOUNT
print(f"save first, reply lost: node answers {answer}, paid {c.paid('alice')}")
c, answer = save_first("request")
assert answer == "ok" and c.paid("alice") == AMOUNT
print(f"save first, request lost: node answers {answer}, paid {c.paid('alice')}")

rng = random.Random(7)
runs = 10_000
twice_first = twice_saved = 0
for _ in range(runs):
    if rng.random() < 0.10:                      # made-up: one call in ten times out
        lost = rng.choice(["reply", "request"])
        twice_first += first_design(lost).paid("alice") > AMOUNT
        twice_saved += save_first(lost)[0].paid("alice") > AMOUNT
assert twice_first > 0 and twice_saved == 0
print(f"withdrawals {runs}: paid twice, first design {twice_first}, save first {twice_saved}")
