"""Scale the gas per holder measured in Foundry (cmd/facts.out) to 10,000 holders.

A toy estimate: it uses our toy contract's cost, and leaves out the base cost of the transaction.
"""
from pathlib import Path

facts = dict(l.split() for l in Path("../cmd/facts.out").read_text().split("\n") if l.startswith("push."))
per = int(facts["push.per_holder"])
HOLDERS = 10_000
TX_CAP = 2 ** 24  # EIP-7825, live on Ethereum since 3 December 2025

total = per * HOLDERS
fits = TX_CAP // per
pages = -(-HOLDERS // fits)
assert total > 20 * TX_CAP
assert 300 < fits < 500
assert fits * per <= TX_CAP < (fits + 1) * per

print("gas per holder", per)
print("holders", HOLDERS)
print("total gas", total)
print("cap per transaction", TX_CAP)
print("holders that fit in one transaction", fits)
print("transactions needed at least", pages)
