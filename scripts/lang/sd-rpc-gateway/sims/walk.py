"""One balance call through the toy gateway, then the same call again. All state is made up.

The key's budget uses Alchemy's published price and free allowance (see _facts.py).
"""
from _facts import FREE_UNITS_PER_SECOND, UNITS, WINDOW_SECONDS

LAG_LIMIT = 1
HEIGHTS = {1: 101, 2: 101, 3: 100, 4: 101, 5: 70}      # polled from the five nodes
HASHES = {101: "101a"}
BALANCES = {"101a": 15}                                 # Alice's balance at that block
cache, budget, asked_nodes = {}, FREE_UNITS_PER_SECOND * WINDOW_SECONDS, []


def balance(tag):
    global budget
    assert budget >= UNITS["eth_getBalance"]
    budget -= UNITS["eth_getBalance"]
    head = max(HEIGHTS.values())
    number = head if tag == "latest" else tag
    key = ("Alice", HASHES[number])
    if key in cache:
        return number, "hit", None, cache[key]
    ready = [n for n, h in HEIGHTS.items() if h >= number and h >= head - LAG_LIMIT]
    node = ready[0]
    asked_nodes.append(node)
    cache[key] = BALANCES[HASHES[number]]
    return number, "miss", node, cache[key]


first = balance("latest")
second = balance("latest")
assert first == (101, "miss", 1, 15)
assert second == (101, "hit", None, 15)
assert asked_nodes == [1]                               # the second call reached no node

print(f"latest is block {first[0]} hash {HASHES[first[0]]}")
print(f"first {first[1]}")
print(f"node {first[2]}")
print(f"balance {first[3]}")
print(f"second {second[1]}")
