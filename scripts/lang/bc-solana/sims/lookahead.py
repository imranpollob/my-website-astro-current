"""Why a call may not know what it touches until it runs: the payee is read from storage."""


def payout(storage):
    touched = ["payout", "note"]
    payee = storage["note"]
    touched.append(payee)
    return touched


before = payout({"note": "bob"})
after = payout({"note": "carol"})                                       # an earlier transaction changed it
assert before == ["payout", "note", "bob"] and after == ["payout", "note", "carol"]
assert set(before) != set(after)
print("before " + " ".join(before))
print("after " + " ".join(after))
