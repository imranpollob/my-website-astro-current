"""The trade-offs: side by side checking, memory for contracts, and what spending links."""
from _ledger import NOTES, OWNER, PAY_BOB, PAY_CAROL, VOTE_CALLS, spend, votes_after, why_rejected

# Two transactions that spend different notes: either order gives the same unspent set.
left = {"signer": "Alice", "spend": ["two"], "make": {"x": ("B1", 19)}}
right = {"signer": "Alice", "spend": ["one"], "make": {"y": ("C1", 9)}}
lr = spend(spend(NOTES, left)[0], right)[0]
rl = spend(spend(NOTES, right)[0], left)[0]
assert lr == rl
print("different notes, both orders give the same set:", lr == rl)

# Two that name the same note: they collide, and only one can happen.
rival = {"signer": "Alice", "spend": ["two"], "make": {"z": ("C1", 19)}}
assert not set(left["spend"]) & set(right["spend"]) and set(left["spend"]) & set(rival["spend"])
print("same note:", why_rejected(spend, spend(NOTES, left)[0], rival))

# A contract keeps a number and changes it, call after call.
seen = votes_after(VOTE_CALLS)
print("contract storage after three calls:", " -> ".join(map(str, seen)))
assert seen == [0, 1, 2, 3]

# Spending notes from two addresses in one transaction shows they share a spender.
after_bob = spend(NOTES, PAY_BOB)[0]
linked = sorted(after_bob[i][0] for i in PAY_CAROL["spend"])
print("linked by paying Carol:", linked)
assert linked == ["A2", "A4"] and {OWNER[a] for a in linked} == {"Alice"}
