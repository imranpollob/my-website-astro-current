"""Alice's payment through the final design, step by step."""
from _facts import ONLINE_HOLD_DAYS
from _pay import Guarded, legal

ORDER, CENTS, KEY, BALANCE = 42, 4000, "k7f3", 10000

pay = Guarded()
print(f"order {ORDER} amount {CENTS} key {KEY}: {pay.state}")
saved, holds = {}, []


def authorize(key):
    if key not in saved:
        holds.append(CENTS)
        saved[key] = "approved"
    return saved[key]


authorize(KEY)                      # the reply is lost
assert pay.state == "created"
print("reply lost")
assert authorize(KEY) == "approved" and holds == [CENTS]
pay.apply("evt-auth", "authorized")
print(f"retry: same answer, holds {len(holds)}, {pay.state}, available {BALANCE - CENTS} of {BALANCE}")
pay.apply("evt-capture", "captured")
print(pay.state)
assert pay.apply("evt-auth-late", "authorized") == "ignored"
print(f"old authorized: ignored, {pay.state}")
pay.apply("report-payout", "settled")
assert legal(pay.history) and ONLINE_HOLD_DAYS == 7
print(f"report: {pay.state}")
