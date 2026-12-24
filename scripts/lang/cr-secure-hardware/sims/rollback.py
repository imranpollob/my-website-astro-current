"""Toy rollback: a sealed running total is still valid when it is old."""
from _box import DAY_CAP, LIMIT, CountingBox


def spend(box):
    paid = 0
    while box.pay(LIMIT):
        paid += LIMIT
    return paid


box = CountingBox()
morning = box.save()
first = spend(box)
assert first == DAY_CAP and not box.pay(LIMIT)
print(f"first run: {first} coins signed, then refused")

box = CountingBox()                 # restart: memory is empty
assert box.load(morning)            # the old sealed copy opens fine
second = spend(box)
print(f"after restart with the old copy: {second} more signed")
assert first + second == 2 * DAY_CAP
print(f"total {first + second} coins against a cap of {DAY_CAP}")

# Same attack with a count the server cannot rewind.
counter = [0]
box = CountingBox(counter)
morning = box.save()
assert spend(box) == DAY_CAP
box = CountingBox(counter)
assert not box.load(morning)
print("with an outside counter: old copy refused")
