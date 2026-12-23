"""The trap: a parent that hashes only the total of its children.

Chalkias, Chatzigiannis and Ji, "Broken Proofs of Solvency" (2022), section 4.1.
"""
from _toy import leaf, num, parent, sha

ALICE, BOB = leaf("Alice", 30), leaf("Bob", 20)
TRUE_OWED = ALICE[0] + BOB[0]


def weak(total, left_hash, right_hash):
    return sha(b"\x01", num(total), left_hash, right_hash)


# The exchange publishes the larger balance as the total.
claimed = max(ALICE[0], BOB[0])
root = weak(claimed, ALICE[1], BOB[1])
told_alice_bob_has = claimed - ALICE[0]
told_bob_alice_has = claimed - BOB[0]
alice_ok = weak(ALICE[0] + told_alice_bob_has, ALICE[1], BOB[1]) == root
bob_ok = weak(told_bob_alice_has + BOB[0], ALICE[1], BOB[1]) == root

assert TRUE_OWED == 50 and claimed == 30
assert told_alice_bob_has == 0 and told_bob_alice_has == 10
assert alice_ok and bob_ok                      # both pass, 20 coins vanished

# The fix: hash each child's amount. The same two stories give two different parents.
story_alice = parent(ALICE, (told_alice_bob_has, BOB[1]))
story_bob = parent((told_bob_alice_has, ALICE[1]), BOB)
assert story_alice[0] == story_bob[0] == 30
assert story_alice[1] != story_bob[1]           # one published root cannot match both

print(f"true owed {TRUE_OWED}")
print(f"claimed {claimed}")
print(f"told alice bob has {told_alice_bob_has}")
print(f"told bob alice has {told_bob_alice_has}")
print(f"weak alice {'pass' if alice_ok else 'fail'} bob {'pass' if bob_ok else 'fail'}")
print(f"fixed roots equal {story_alice[1] == story_bob[1]}")
