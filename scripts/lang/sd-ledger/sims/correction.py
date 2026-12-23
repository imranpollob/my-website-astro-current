"""Alice was charged 50 instead of 5. The fix is new entries: a reversal, then the right one."""
from _ledger import Ledger

led = Ledger()
led.post([("bank", -100), ("alice", 100)])
seen = []
for label, lines in [("wrong", [("alice", -50), ("bob", 50)]),
                     ("reverse", [("alice", 50), ("bob", -50)]),
                     ("right", [("alice", -5), ("bob", 5)])]:
    before = list(led.entries)
    led.post(lines)
    assert led.entries[:len(before)] == before       # nothing old changed
    seen.append((label, lines[0][1], led.cached["alice"]))
assert [s[2] for s in seen] == [50, 100, 95] and led.cached["bob"] == 5
for label, amount, balance in seen:
    print(f"{label} alice {amount:+d} balance {balance}")
print(f"entries kept {len(led.entries)}")
