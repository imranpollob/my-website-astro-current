"""Updates arrive as processed, and a slot can be skipped. A toy chain."""

# (slot, what happens to it later, coins paid to Alice in it)
SLOTS = [(100, "finalized", 0), (101, "dropped", 5), (102, "finalized", 0), (103, "finalized", 3)]

pending, final, sent = {}, 0, []
for slot, fate, paid in SLOTS:
    if paid:
        pending[slot] = paid
        sent.append(f"slot {slot} processed alice +{paid}")
    # The node never sends an undo: the service watches the slots and writes the notice.
    amount = pending.pop(slot, 0)
    if fate == "finalized":
        final += amount
        sent.append(f"slot {slot} finalized")
    else:
        sent.append(f"slot {slot} dropped")

canonical = sum(paid for _, fate, paid in SLOTS if fate == "finalized")
assert final == canonical == 3                       # Alice's +5 from slot 101 never became final
assert not pending
ignore_notices = sum(paid for _, _, paid in SLOTS)
assert ignore_notices == 8 != canonical              # a client that never hears "dropped" is wrong

print("\n".join(sent))
print(f"alice final {final}")
print(f"alice if drops are ignored {ignore_notices}")
