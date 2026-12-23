"""Toy reconciliation: the processor's report against the shop's records, fixed through the same state machine."""
from _pay import Guarded, legal

# order, amount in cents, what the shop's records reached from webhooks
OURS = [(40, 2500, "captured"), (41, 6000, "captured"), (42, 4000, "authorized"), (43, 1500, "captured")]
# the processor's report: every order here was captured and paid out
REPORT = [(40, 2500), (41, 6000), (42, 4000), (43, 1500)]

records = {}
for order, cents, state in OURS:
    p = Guarded()
    p.apply(f"hook{order}", state)
    records[order] = (cents, p)

missing = [o for o, c in REPORT if records[o][1].state == "authorized"]
assert missing == [42], "exactly one capture was never seen"
assert all(records[o][0] == c for o, c in REPORT), "amounts agree"
for o, c in REPORT:
    print(f"order {o} amount {c} ours {records[o][1].state} report captured")
print(f"missed capture: order {missing[0]}")
for o, c in REPORT:
    p = records[o][1]
    p.apply(f"report-capture{o}", "captured")   # a repeat for the others: changes nothing
    p.apply(f"report-payout{o}", "settled")
    assert p.state == "settled" and legal(p.history) and p.history.count("captured") == 1
print("after the report: all 4 settled, each captured once")
