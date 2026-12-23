"""The first design: publish every balance under a coded name."""
from _toy import CUSTOMERS, leaf, sha

BOB_LATER = 90


def publish(customers):
    """The code is the same in every list, so lines can be followed over time."""
    return {sha(b"code:", n.encode()).hex()[:6]: b for n, b in customers if n != "empty"}


before = publish(CUSTOMERS)
after = publish([(n, BOB_LATER if n == "Bob" else b) for n, b in CUSTOMERS])
changed = sorted(k for k in before if before[k] != after[k])

assert sum(before.values()) == 200              # anyone can add the lines
assert len(before) == 7
assert len(changed) == 1
code = changed[0]
assert after[code] - before[code] == 70         # Mallory sees one line grow by seventy

print(f"lines {len(before)}")
print(f"total {sum(before.values())}")
for k in before:
    print(f"line {k} {before[k]} {after[k]}")
print(f"grew {code} by {after[code] - before[code]}")
