"""Every rule a card states, one assert each."""
from _policy import COIN, NEW_ADDRESS_WAIT, Signer, digest, request
from _traffic import day

T = 10 * NEW_ADDRESS_WAIT
saved = {("alice", "alice-home"): 0, ("alice", "alice-new"): T - 3600}

# the narrow door
s = Signer(saved)
bad = request("x1", "alice", 1 * COIN, "alice-home", key=b"not the service")
assert s.submit(T, bad) == "refused"
ok = request("r1", "alice", 3 * COIN, "alice-home")
assert s.submit(T, ok) == "signed"
assert s.submit(T + 1, ok) == "signed" and len(s.spent) == 1          # same id, signed once
assert s.submit(T + 2, request("r1", "alice", 9 * COIN, "alice-home")) == "refused"   # id reused
print("door: forged refused, repeat signed once, reused id refused")

# refuse beats hold beats yes
s = Signer(saved)
assert s.submit(T, request("a", "alice", 3 * COIN, "alice-home")) == "signed"
assert s.submit(T, request("b", "alice", 40 * COIN, "alice-home")) == "held"
assert s.submit(T, request("c", "mallory", 40 * COIN, "mallory-box")) == "refused"   # unsaved and over
assert s.submit(T, request("d", "alice", 1 * COIN, "alice-new")) == "refused"        # added an hour ago
print("rules: 3 saved signed, 40 saved held, 40 unsaved refused, fresh address refused")

# approvals
s = Signer(saved)
req = request("w", "alice", 40 * COIN, "alice-home")
assert s.submit(T, req) == "held"
assert s.approve(T, "w", "approver1", digest(req), initiator="approver1") == "held"   # the asker cannot approve
assert not s.held["w"][1]
assert s.approve(T, "w", "a stranger", digest(req)) == "held"
assert s.approve(T, "w", "approver1", digest(req)) == "held"
assert s.approve(T, "w", "approver1", digest(req)) == "held"            # one person twice is one
changed = dict(req, amount=400 * COIN)
assert s.approve(T, "w", "approver2", digest(changed)) == "held"        # approval of another request
assert not s.spent
assert s.approve(T, "w", "approver3", digest(req)) == "signed"
assert len(s.spent) == 1
print("approvals: asker and repeat do not count, changed request does not match, two of three signs")

# every request leaves a line, including the refused ones
ids = {rid for _, rid, _ in s.log}
assert ids == {"w"}
assert sum("approval refused" in w for _, _, w in s.log) == 2
s = Signer(saved)
s.submit(T, bad)
assert [w for _, _, w in s.log] == ["received", "refused: not from the withdrawal service"]
print("log: refusals are written too")

# the normal day, at three per-request limits
for limit in (1, 10, 100):
    traffic = day()
    everyone = {(f"c{i}", f"a{i}"): 0 for _, i, _ in traffic}
    s = Signer(everyone, limit=limit * COIN)
    held = over = 0
    for t, i, amount in traffic:
        d = s.submit(T + t, request(f"n{i}", f"c{i}", amount, f"a{i}"))
        held += d == "held"
        over += amount > limit * COIN
    assert held == over   # the totals never hold an honest payment on this day
    print(f"limit {limit}: {held} held, one stolen request up to {limit}")
