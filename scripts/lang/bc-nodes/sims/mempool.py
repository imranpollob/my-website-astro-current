"""Toy mempools: each node checks a payment before keeping it, and keeps its own list."""
from _node import START, apply

PAY = {  # signer, sender, receiver, amount, nonce
    "alice": ("Alice", "Alice", "Bob", 3, 0),
    "carol": ("Carol", "Carol", "Alice", 1, 0),
    "mallory": ("Mallory", "Mallory", "Bob", 1000, 0),
}


def receive(pool, name):
    try:
        apply(START, PAY[name])
    except ValueError:
        return False
    pool.add(name)
    return True


if __name__ == "__main__":
    a, b = set(), set()
    assert receive(a, "alice") and receive(b, "alice")
    assert receive(a, "carol")          # not yet at node B
    assert not receive(a, "mallory")    # spends money Mallory does not have
    assert a == {"alice", "carol"} and b == {"alice"}
    print("node A", sorted(a))
    print("node B", sorted(b))

    # a block includes Alice's payment: it leaves both mempools
    for pool in (a, b):
        pool.discard("alice")
    assert a == {"carol"} and b == set()
    print("after the block: A", sorted(a), "B", sorted(b))
