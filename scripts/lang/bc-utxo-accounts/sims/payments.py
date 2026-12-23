"""The same two payments in both ledgers: notes used up and made, fees, and final holdings."""
from itertools import combinations

from _ledger import (ACCOUNTS, NOTES, PAY_BOB, PAY_CAROL, SEND_BOB, SEND_CAROL, balance, coins,
                     spend, transfer)


def show(notes):
    return ", ".join(f"{a}={coins(v)}" for a, v in notes.values())


print("start notes:", show(NOTES), "| Alice's sum:", coins(balance(NOTES, "Alice")))
assert balance(NOTES, "Alice") == 80 == ACCOUNTS["Alice"][0]

after_bob, fee1 = spend(NOTES, PAY_BOB)
print("pay Bob: in 5, out 3 + 1.9, fee", coins(fee1))
assert fee1 == 1 == NOTES["five"][1] - 30 - 19  # the fee is what the outputs leave over
assert "five" not in after_bob  # the note is spent whole
assert balance(after_bob, "Alice") == 49 and balance(after_bob, "Bob") == 30
print("  unspent now:", show(after_bob))

# Carol's three plus a fee of 0.1: no single note covers it, and only one pair does.
need = 30 + 1
assert max(v for _, v in after_bob.values() if _.startswith("A")) < need
mine = [k for k, (a, _) in after_bob.items() if a.startswith("A")]
pairs = [p for p in combinations(mine, 2) if sum(after_bob[k][1] for k in p) >= need]
assert [sorted(p) for p in pairs] == [sorted(PAY_CAROL["spend"])]
after_carol, fee2 = spend(after_bob, PAY_CAROL)
paid_in = sum(after_bob[k][1] for k in PAY_CAROL["spend"])
print(f"pay Carol: in 2 + 1.9 = {coins(paid_in)}, out 3 + 0.8, fee {coins(fee2)}")
assert paid_in == 39 and fee2 == 1
print("  unspent now:", show(after_carol))

acc1 = transfer(ACCOUNTS, SEND_BOB)
assert acc1["Alice"] == (49, 1) and acc1["Bob"] == (30, 0)
print("account after Bob: Alice", coins(acc1["Alice"][0]), "nonce", acc1["Alice"][1], "| Bob", coins(acc1["Bob"][0]))
acc2 = transfer(acc1, SEND_CAROL)
assert acc2["Alice"] == (18, 2) and acc2["Carol"] == (30, 0)
print("account after Carol: Alice", coins(acc2["Alice"][0]), "nonce", acc2["Alice"][1], "| Carol", coins(acc2["Carol"][0]))

# Both ledgers leave Alice, Bob and Carol holding the same amounts (fees go elsewhere).
for who in ("Alice", "Bob", "Carol"):
    assert balance(after_carol, who) == acc2[who][0], who
    print(f"final {who}: notes {coins(balance(after_carol, who))}, account {coins(acc2[who][0])}")
assert fee1 + fee2 == 80 - sum(acc2[p][0] for p in acc2) == 2
