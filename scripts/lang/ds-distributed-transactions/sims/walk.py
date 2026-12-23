"""The two walks on the cards: one withdrawal that lands, and one that lands and fails."""
BAL, AMOUNT, NONCE = 5, 4, 7


def walk(succeeds):
    balance, held, outbox = BAL, 0, []
    # one local transaction: the hold and the outbox row
    held, outbox = AMOUNT, [{"nonce": NONCE, "tx": None}]
    after_hold = (balance, held, balance - held)
    outbox[0]["tx"] = f"pay {AMOUNT} nonce {NONCE}"       # the relay signs once, saves, sends
    on_chain = AMOUNT if succeeds else 0
    # once final: settle the hold, or release it
    if succeeds:
        balance, held = balance - AMOUNT, 0
    else:
        held = 0
    return after_hold, outbox[0]["tx"], (balance, held, balance - held), on_chain


for ok, name in ((True, "lands"), (False, "fails")):
    held_view, tx, end, got = walk(ok)
    assert held_view == (5, 4, 1)
    assert end == ((1, 0, 1) if ok else (5, 0, 5)) and got == (4 if ok else 0)
    print(f"{name}: hold balance {held_view[0]} held {held_view[1]} free {held_view[2]}")
    print(f"{name}: signed '{tx}'")
    print(f"{name}: end balance {end[0]} held {end[1]} free {end[2]} wallet {got}")
