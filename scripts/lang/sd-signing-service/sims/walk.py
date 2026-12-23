"""Alice withdraws 40 coins: the lines the log gets."""
from _policy import COIN, NEW_ADDRESS_WAIT, Signer, digest, request

T = 10 * NEW_ADDRESS_WAIT
s = Signer({("alice", "alice-home"): 0})
req = request("w1", "alice", 40 * COIN, "alice-home")
assert s.submit(T, req) == "held"
assert s.approve(T + 60, "w1", "approver1", digest(req)) == "held"
assert s.approve(T + 90, "w1", "approver3", digest(req)) == "signed"
for _, _, what in s.log:
    print(what)
assert [w for _, _, w in s.log] == ["received", "sender ok", "address ok", "held: over the limit",
                                    "approved by approver1", "approved by approver3", "signed"]
