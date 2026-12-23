"""The toy state as a trie: its shape, its node hashes, and that order does not matter."""
import random

from _trie import ADDR, PATH, accounts, build, hashes, label, record, short, trie

state = accounts()
root = trie(state)
for name in state:
    print(f"{name}: address 0x{ADDR[name].hex()[:8]}..., path {PATH[name][:6]}..., balance {state[name].balance}, nonce {state[name].nonce}")

nodes = list(root.walk())
branches = [n for n in nodes if not n.is_leaf]
assert len(nodes) == 8 and len(branches) == 3
for n in nodes:
    print(f"{label(n)}: {short(n.hash())}" + (f" skips {n.skip!r}" if n.skip else ""))
print("nodes:", len(nodes))

# Alice and Bob sit one branch down, Carol and Mallory under a branch that skips one digit.
a, c = PATH["Alice"], PATH["Carol"]
assert sorted(root.children) == sorted({a[0], c[0], PATH["Vault"][0]})
assert root.children[a[0]].skip == "" and len(root.children[a[0]].children) == 2
assert root.children[c[0]].skip == c[1] and len(root.children[c[0]].children) == 2
assert all(len(p) == 64 for p in PATH.values())
depth = {label(x): 1 for x in [root]}


def walk(node, d):
    depth[label(node)] = d
    for k in node.children.values():
        walk(k, d + 1)


walk(root, 1)
assert max(depth.values()) == 3
print("digits in a path: 64, nodes on the longest toy path:", max(depth.values()))

# The same accounts give the same root, whatever order they arrive in.
rng = random.Random(7)
items = list(state.items())
for _ in range(50):
    rng.shuffle(items)
    assert build({PATH[n]: record(x) for n, x in items}).hash() == root.hash()
print("state root:", short(root.hash()), "in any insertion order")
