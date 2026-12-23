"""A withdrawal is two writes: take 4 from Alice's balance, and add a row saying 4 must be paid.
Crash the toy database at every point, with and without a transaction, and count what survives."""
BALANCE, AMOUNT = 5, 4


def run(crash_after, transaction):
    """crash_after = how many of the steps happened before the crash. Returns (balance, to_pay) after restart."""
    disk = {"balance": BALANCE, "to_pay": 0}
    pending = dict(disk)
    steps = ["take", "note"] + (["commit"] if transaction else [])
    for op in steps[:crash_after]:
        if op == "take":
            pending["balance"] -= AMOUNT
        elif op == "note":
            pending["to_pay"] += AMOUNT
        if not transaction or op == "commit":
            disk = dict(pending)
    return disk["balance"], disk["to_pay"]


for transaction in (False, True):
    label = "with a transaction" if transaction else "no transaction"
    for k in range((3 if transaction else 2) + 1):
        balance, to_pay = run(k, transaction)
        whole = balance + to_pay == BALANCE
        print(f"{label:18} crash after step {k}: balance={balance} to_pay={to_pay} {'ok' if whole else 'MONEY LOST'}")
        assert whole or (not transaction and k == 1)
assert run(1, False) == (1, 0)        # the half-done state: taken, never noted
assert run(1, True) == (5, 0) and run(2, True) == (5, 0) and run(3, True) == (1, 4)


def commit(flush_before_reply, crash_before_flush):
    log_on_disk, replied = [], False
    record = ("balance", 1)
    if flush_before_reply:
        log_on_disk.append(record)
        replied = True
    else:
        replied = True
        if not crash_before_flush:
            log_on_disk.append(record)
    recovered = dict(log_on_disk).get("balance", BALANCE)
    return replied, recovered


print("flush then reply, crash:", commit(True, True))
print("reply then flush, crash:", commit(False, True))
assert commit(True, True) == (True, 1)      # told "committed", still there after the crash
assert commit(False, True) == (True, 5)     # told "committed", gone
