"""What one snapshot cannot see: coins borrowed for the day, and debts kept outside the tree."""
from _toy import CUSTOMERS, SHORT_HELD

BORROWED = 50
owed = sum(b for _, b in CUSTOMERS)
days = [("before", SHORT_HELD), ("snapshot", SHORT_HELD + BORROWED), ("after", SHORT_HELD)]
passes = [held >= owed for _, held in days]

assert BORROWED == 50 and [h for _, h in days] == [160, 210, 160]
assert passes == [False, True, False]

for (name, held), ok in zip(days, passes):
    print(f"{name} held {held} owed {owed} {'covers' if ok else 'short'}")
