"""Toy: a box with no rules of its own. The key never leaves, and the bad payment is signed."""
from _box import ALICE_COINS, MALLORY_COINS, Box, check_signature, pack

box = Box()
try:
    box.export_key()
    raise AssertionError("key left the box")
except PermissionError as e:
    print("export:", e)

alice = [("alice", ALICE_COINS)]
mallory = [("mallory", MALLORY_COINS)]
for who, req in (("alice", alice), ("mallory", mallory)):
    sig = box.sign(req)
    assert sig is not None and check_signature(box.public, pack(req), sig)
    print(f"{who} asks {req[0][1]} coins: signed, signature verifies")
