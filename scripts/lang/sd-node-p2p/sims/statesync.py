"""State sync on a toy Merkle tree (SHA-256, not Ethereum's trie): each range of accounts carries a proof."""
import hashlib


def h(data):
    return hashlib.sha256(data.encode()).hexdigest()


ACCOUNTS = [("Alice", 40), ("Bob", 25), ("Carol", 10), ("Dave", 5), ("Erin", 30), ("Frank", 12), ("Grace", 8), ("Heidi", 20)]


def leaf(name, balance):
    return h(f"leaf|{name}|{balance}")


def node(a, b):
    return h(f"node|{a}|{b}")


levels = [[leaf(*a) for a in ACCOUNTS]]
while len(levels[-1]) > 1:
    row = levels[-1]
    levels.append([node(row[i], row[i + 1]) for i in range(0, len(row), 2)])
ROOT = levels[-1][0]        # the state root a block header commits to


def serve(i):
    """Range i holds accounts 2i and 2i+1. The proof is the sibling hashes from their parent to the root."""
    proof, pos = [], i
    for row in levels[1:-1]:
        proof.append((pos % 2, row[pos ^ 1]))
        pos //= 2
    return ACCOUNTS[2 * i:2 * i + 2], proof


def check(accounts, proof):
    cur = node(leaf(*accounts[0]), leaf(*accounts[1]))
    for is_right, sibling in proof:
        cur = node(sibling, cur) if is_right else node(cur, sibling)
    return cur == ROOT


for i in range(4):
    assert check(*serve(i))
accounts, proof = serve(0)
forged = [accounts[0], ("Bob", 2500)]
assert not check(forged, proof)
print("ranges 4 accounts 8 all_fit True")
print(f"root {ROOT[:4]}")
print(f"forged Bob 25 to 2500 fits {check(forged, proof)}")
