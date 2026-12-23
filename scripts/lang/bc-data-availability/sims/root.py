"""A toy state: four balances and one short fingerprint of them, the same tree as part 22.

The tree is a small binary Merkle tree over four accounts, not Ethereum's state tree.
"""
import hashlib


def sha(b):
    return hashlib.sha256(b).digest()


# official SHA-256 known answer (FIPS 180-4 example "abc")
assert sha(b"abc").hex() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

NAMES = ("Alice", "Bob", "Carol", "Mallory")
STATE = {"Alice": 3, "Bob": 1, "Carol": 5, "Mallory": 1}  # where part 22's batch ended


def leaf(name, amount):
    return sha(b"\x00" + f"{name}:{amount}".encode())


def node(a, b):
    return sha(b"\x01" + a + b)


def root(state):
    level = [leaf(n, state[n]) for n in NAMES]
    while len(level) > 1:
        level = [node(level[i], level[i + 1]) for i in range(0, len(level), 2)]
    return level[0]


def main():
    r = root(STATE).hex()[:4]
    assert r == "2ffa"  # the root part 22 shows for these balances
    assert sum(STATE.values()) == 10 and STATE["Carol"] == 5
    changed = dict(STATE, Carol=4)
    r2 = root(changed).hex()[:4]
    assert r2 != r
    print("state " + " ".join(f"{n} {STATE[n]}" for n in NAMES))
    print(f"root {r}")
    print(f"changed Carol {changed['Carol']} root {r2}")


if __name__ == "__main__":
    main()
