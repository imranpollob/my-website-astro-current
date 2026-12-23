"""Lock, mint, pay, burn, release: wrapped supply on the far chain equals the ether in the vault after every step."""
from _bridge import Bridge


def show(tag, b):
    assert b.supply() == b.vault, tag
    held = " ".join(f"{k} {v}" for k, v in b.wrapped.items() if v)
    print(f"{tag} vault {b.vault} supply {b.supply()} held {held}")


b = Bridge()
b.lock(5)
assert b.mint(1, "Alice", 5)
show("alice_locks", b)
b.lock(3)
assert b.mint(2, "Carol", 3)
show("carol_locks", b)
b.pay("Alice", "Bob", 2)
show("alice_pays_bob", b)
assert b.burn("Bob", 2)  # Bob never locked anything
show("bob_burns", b)
assert b.home == {"Bob": 2} and b.vault == 6 and b.wrapped == {"Alice": 3, "Bob": 0, "Carol": 3}
