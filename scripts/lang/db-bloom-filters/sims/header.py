"""The Ethereum logs filter: checked against one real block, then its arithmetic."""
import json

from _bloom import (APPROVAL, ETH_BITS, TRANSFER, eth_bloom, eth_maybe, eth_positions, formula, padded, who)

block = json.load(open("block.json"))
logs = [(bytes.fromhex(l["address"][2:]), [bytes.fromhex(t[2:]) for t in l["topics"]]) for l in block["logs"]]
header = int(block["logsBloom"], 16)
assert eth_bloom(logs) == header  # our construction rebuilds the real header filter
items = {x for a, t in logs for x in [a, *t]}
print("block", block["number"], "logs", len(logs), "distinct_items", len(items), "bits_set", bin(header).count("1"), "of", ETH_BITS)
assert any(t and t[0] == TRANSFER for _, t in logs)
assert len(block["logsBloom"]) == 2 + ETH_BITS // 4

alice = padded(who("Alice"))
assert len(alice) == 32 and alice[:12] == bytes(12)
print("transfer_topic 0x" + TRANSFER.hex(), "positions", eth_positions(TRANSFER))
print("alice_address 0x" + who("Alice").hex())
print("alice_topic positions", eth_positions(alice))
assert len(set(eth_positions(alice))) == 3 and len(set(eth_positions(TRANSFER))) == 3

# the filter holds one bag of items: it cannot say which came from the same log
bob, carol = padded(who("Bob")), padded(who("Carol"))
token, other = who("token"), who("other-token")
two = [(token, [TRANSFER, bob, carol]), (other, [APPROVAL, alice, bob])]
f = eth_bloom(two)
assert eth_maybe(f, TRANSFER) and eth_maybe(f, alice)
assert not any(t[0] == TRANSFER and alice in t[1:] for _, t in two)
print("transfer from Bob plus approval by Alice: maybe, and no transfer touches Alice")

# fixed size: the more items, the more lit bits, the more false maybes (one item, three bits)
for n in (100, 300, 1000, 2000, 3000):
    lit = 1 - (1 - 1 / ETH_BITS) ** (3 * n)
    print(f"items {n:5} lit {lit:.3f} false_maybe {formula(ETH_BITS, 3, n):.4f}")
