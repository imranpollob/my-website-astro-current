"""A toy rollup: deposits into a layer one contract, one batch, a replay from posted data, and an exit.

The state tree here is a small binary Merkle tree over four accounts, not Ethereum's state tree.
"""
import hashlib


def sha(b):
    return hashlib.sha256(b).digest()


# official SHA-256 known answer (FIPS 180-4 example "abc")
assert sha(b"abc").hex() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

NAMES = ("Alice", "Bob", "Carol", "Mallory")


def leaf(name, amount):
    return sha(b"\x00" + f"{name}:{amount}".encode())


def node(a, b):
    return sha(b"\x01" + a + b)


def tree(state):
    level = [leaf(n, state[n]) for n in NAMES]
    levels = [level]
    while len(level) > 1:
        level = [node(level[i], level[i + 1]) for i in range(0, len(level), 2)]
        levels.append(level)
    return levels


def root(state):
    return tree(state)[-1][0]


def proof(state, name):
    i, out = NAMES.index(name), []
    for level in tree(state)[:-1]:
        out.append(("left" if i % 2 else "right", level[i ^ 1]))
        i //= 2
    return out


def verify(name, amount, path, want):
    h = leaf(name, amount)
    for side, sib in path:
        h = node(sib, h) if side == "left" else node(h, sib)
    return h == want


def execute(state, payments):
    new = dict(state)
    for who, to, amount in payments:
        assert new[who] >= amount > 0, "not enough coins"
        new[who] -= amount
        new[to] += amount
    return new


class Contract:
    """The layer one rollup contract: holds deposits and the current state root."""

    def __init__(self):
        self.held, self.root, self.deposits, self.posted, self.claimed = 0, None, {n: 0 for n in NAMES}, [], set()

    def deposit(self, name, amount):
        self.deposits[name] += amount
        self.held += amount
        self.root = root(self.deposits)

    def post(self, payments, old, new):
        if old != self.root:
            return False
        self.posted.append(list(payments))  # the data is published with the batch
        self.root = new  # the toy takes the new root on trust: proofs come in a later part
        return True

    def exit(self, name, amount, path):
        if name in self.claimed or not verify(name, amount, path, self.root):
            return False
        self.claimed.add(name)
        self.held -= amount
        return True


def short(h):
    return h.hex()[:4]


def show(state):
    return " ".join(f"{n} {state[n]}" for n in NAMES)


DEPOSITS = {"Alice": 4, "Bob": 3, "Carol": 2, "Mallory": 1}
BATCH = [("Alice", "Bob", 2), ("Bob", "Carol", 4), ("Carol", "Alice", 1)]

c = Contract()
for n in NAMES:
    c.deposit(n, DEPOSITS[n])
assert c.held == sum(DEPOSITS.values()) == 10
print(f"deposits {show(DEPOSITS)}")
print(f"held {c.held}")

# one batch
old = c.root
state = dict(DEPOSITS)
for i, p in enumerate(BATCH, 1):
    state = execute(state, [p])
    print(f"step {i} {p[0]} pays {p[1]} {p[2]} then {show(state)}")
new = root(state)
print(f"old_root {short(old)} new_root {short(new)}")
assert state == {"Alice": 3, "Bob": 1, "Carol": 5, "Mallory": 1}
assert c.post(BATCH, old, new) and c.root == new
assert c.held == sum(state.values()) == 10

# a second batch built on the outdated root is refused
stale = [("Bob", "Alice", 1)]
stale_new = root(execute(DEPOSITS, stale))
assert not c.post(stale, old, stale_new) and c.root == new
print(f"stale_batch old {short(old)} new {short(stale_new)} held_root {short(c.root)} refused yes")

# anyone rebuilds the state from the deposits and the posted data alone
rebuilt = dict(c.deposits)
for payments in c.posted:
    rebuilt = execute(rebuilt, payments)
assert rebuilt == state and root(rebuilt) == c.root
print(f"rebuilt {show(rebuilt)} root {short(root(rebuilt))} match yes")

# change one amount in the data and the root no longer matches
edited = [("Alice", "Bob", 1)] + BATCH[1:]
bad = execute(c.deposits, edited)
assert root(bad) != c.root
print(f"edited first_amount 1 root {short(root(bad))} match no")

# the operator is gone: Carol exits with a proof against the stored root
path = proof(rebuilt, "Carol")
assert len(path) == 2
assert not c.exit("Carol", 6, path), "a larger claim must fail"
assert c.exit("Carol", rebuilt["Carol"], path)
assert not c.exit("Carol", rebuilt["Carol"], path), "no second payout"
assert c.held == 5 == sum(state.values()) - state["Carol"]
print("carol_path " + " ".join(f"{side}:{short(h)}" for side, h in path))
print(f"exit Carol {rebuilt['Carol']} held {c.held}")
