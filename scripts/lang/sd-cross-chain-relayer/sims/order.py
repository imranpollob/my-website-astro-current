"""A channel that keeps order: the far side accepts only the next number."""


class Ordered:
    def __init__(self):
        self.next, self.applied = 1, []

    def deliver(self, seq):
        if seq != self.next:
            return False
        self.applied.append(seq)
        self.next += 1
        return True


far = Ordered()
waiting = []
for seq in (1, 2, 4, 5):                       # number 3 is stuck on the way
    if not far.deliver(seq):
        waiting.append(seq)
assert far.applied == [1, 2] and waiting == [4, 5]
before = list(far.applied)

assert far.deliver(3)
for seq in waiting:
    assert far.deliver(seq)
assert far.applied == [1, 2, 3, 4, 5]

print(f"applied while 3 is stuck {before}, waiting {waiting}")
print(f"applied after 3 arrives {far.applied}")
