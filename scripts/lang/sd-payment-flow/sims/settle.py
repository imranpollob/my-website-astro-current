"""Toy day between two banks: captured payments travel as a batch, and one net sum moves. Amounts in cents."""

# (who, amount) paid with cards of Alice's bank at shops of the other bank; a negative amount is a refund
BATCH = [("Alice", 4000), ("Carol", 2500), ("Dan", 6000), ("Erin", -1500)]

net = sum(a for _, a in BATCH)
assert net == 11000 and len(BATCH) == 4
for who, a in BATCH:
    print(f"item {who} {a}")
print(f"net {net}")
