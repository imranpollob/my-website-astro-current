"""A SIMPLIFIED state trie, shared by the sims and figures.py.

Like Ethereum's (yellow paper appendix D; ethereum.org, Merkle Patricia Trie): the path of an
account is the Keccak-256 hash of its address read one hex digit at a time, a branch node has
sixteen slots, a shared stretch of digits is skipped, and a node is referred to by the hash of
its contents. Unlike Ethereum's: nodes are serialised as plain bytes, not RLP, there is no
separate extension node (a branch carries its skipped digits) and no short-node inlining. So no
hash made here is a real Ethereum state root, and the cards call this a toy.
"""
import random
from collections import namedtuple

from Crypto.Hash import keccak


def H(data: bytes) -> bytes:
    k = keccak.new(digest_bits=256)
    k.update(data)
    return k.digest()


EMPTY_CODE = H(b"")       # code hash of an account with no code (EIP-1052 states the value)
NO_STORAGE = bytes(32)    # this toy's marker for an empty storage trie
ZERO = bytes(32)

Account = namedtuple("Account", "nonce balance storage_root code_hash")


def record(a: Account) -> bytes:
    return f"{a.nonce}|{a.balance}|{a.storage_root.hex()}|{a.code_hash.hex()}".encode()


def read(value: bytes) -> Account:
    n, b, s, c = value.decode().split("|")
    return Account(int(n), int(b), bytes.fromhex(s), bytes.fromhex(c))


class Node:
    def __init__(self, prefix, skip="", rest=None, value=None, children=None):
        self.prefix = prefix              # digits used to reach this node
        self.skip = skip                  # branch: shared digits it jumps over
        self.rest = rest                  # leaf: the digits left
        self.value = value                # leaf: the stored bytes
        self.children = children or {}    # branch: digit -> Node

    @property
    def is_leaf(self):
        return self.rest is not None

    def encode(self) -> bytes:
        if self.is_leaf:
            return b"L" + self.rest.encode() + b":" + self.value
        slots = b"".join(self.children[d].hash() if d in self.children else ZERO for d in "0123456789abcdef")
        return b"B" + self.skip.encode() + b":" + slots

    def hash(self) -> bytes:
        return H(self.encode())

    def walk(self):
        yield self
        for d in sorted(self.children):
            yield from self.children[d].walk()


def build(items: dict, prefix: str = "") -> Node:
    """items: hex path -> value bytes. All paths start with prefix."""
    depth = len(prefix)
    if len(items) == 1:
        (path, value), = items.items()
        return Node(prefix, rest=path[depth:], value=value)
    paths = sorted(items)
    n = 0
    while paths[0][depth + n] == paths[-1][depth + n]:
        n += 1
    skip = paths[0][depth:depth + n]
    at = depth + n
    kids = {}
    for d in sorted({p[at] for p in paths}):
        kids[d] = build({p: v for p, v in items.items() if p[at] == d}, prefix + skip + d)
    return Node(prefix, skip=skip, children=kids)


def prove(root: Node, path: str) -> list:
    """The encoded nodes from the root down to the leaf for path."""
    out, node = [], root
    while True:
        out.append(node.encode())
        if node.is_leaf:
            return out
        at = len(node.prefix) + len(node.skip)
        node = node.children[path[at]]


def verify(want_root: bytes, path: str, proof: list):
    """Returns (value, None) or (None, index of the first node that does not check out)."""
    want, at = want_root, 0
    for i, enc in enumerate(proof):
        if H(enc) != want:
            return None, i
        head, body = enc[1:].split(b":", 1)
        if enc[:1] == b"L":
            return (body, None) if path[at:] == head.decode() else (None, i)
        skip = head.decode()
        if path[at:at + len(skip)] != skip:
            return None, i
        at += len(skip)
        d = int(path[at], 16)
        want, at = body[32 * d:32 * d + 32], at + 1
    return None, len(proof)


def path_of(address: bytes) -> str:
    return H(address).hex()


def slot_path(slot: int) -> str:
    return H(slot.to_bytes(32, "big")).hex()


def storage_trie(slots: dict) -> Node:
    return build({slot_path(k): str(v).encode() for k, v in slots.items() if v})


# ---------- the toy state used on the cards ----------
# Toy addresses, drawn by a seeded search until their hashed paths give a tree two branches deep:
# Alice and Bob share the first digit, Carol and Mallory share the first two, the vault is alone.
def _search():
    rng = random.Random(7)

    def draw(ok):
        while True:
            a = rng.getrandbits(160).to_bytes(20, "big")
            if ok(path_of(a)):
                return a

    alice = draw(lambda p: True)
    pa = path_of(alice)
    bob = draw(lambda p: p[0] == pa[0] and p[1] != pa[1])
    carol = draw(lambda p: p[0] != pa[0])
    pc = path_of(carol)
    mallory = draw(lambda p: p[:2] == pc[:2] and p[2] != pc[2])
    vault = draw(lambda p: p[0] not in (pa[0], pc[0]))
    return {"Alice": alice, "Bob": bob, "Carol": carol, "Mallory": mallory, "Vault": vault}


ADDR = _search()
PATH = {name: path_of(a) for name, a in ADDR.items()}
VAULT_SLOTS = {0: 3, 1: 2, 2: 1}                       # total, Carol's deposit, Mallory's deposit
VAULT_CODE = H(b"toy vault bytecode")


def accounts(**change):
    state = {
        "Alice": Account(0, 5, NO_STORAGE, EMPTY_CODE),
        "Bob": Account(0, 2, NO_STORAGE, EMPTY_CODE),
        "Carol": Account(4, 8, NO_STORAGE, EMPTY_CODE),
        "Mallory": Account(1, 1, NO_STORAGE, EMPTY_CODE),
        "Vault": Account(1, 3, storage_trie(VAULT_SLOTS).hash(), VAULT_CODE),
    }
    state.update(change)
    return state


def trie(state: dict) -> Node:
    return build({PATH[n]: record(a) for n, a in state.items()})


def label(node: Node) -> str:
    """A stable name for a node: the account for a leaf, the digits for a branch."""
    if node.is_leaf:
        return next(n for n, p in PATH.items() if p == node.prefix + node.rest)
    return "root" if not node.prefix else "branch-" + node.prefix + node.skip


def hashes(root: Node) -> dict:
    return {label(n): n.hash() for n in root.walk()}


def short(x: bytes) -> str:
    return x.hex()[:4]
