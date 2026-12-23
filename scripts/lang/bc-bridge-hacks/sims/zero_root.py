"""Toy of the Nomad bug, after the Replica contract: a missing entry reads as zero, and zero was trusted."""

ZERO = "0x00"
PROCESSED = "processed"


class Replica:
    def __init__(self, trusted_at_setup):
        self.confirm_at = {trusted_at_setup: 1}   # root -> time it became trusted
        self.messages = {}                        # message -> root (the real contract keys by hash) it was proven under

    def prove(self, msg, root):
        assert root in self.confirm_at
        self.messages[msg] = root

    def acceptable(self, root, now=100):
        if root == PROCESSED:
            return False
        at = self.confirm_at.get(root, 0)
        return at != 0 and now >= at

    def process(self, msg):
        root = self.messages.get(msg, ZERO)    # never proven reads as zero
        if not self.acceptable(root):
            return False
        self.messages[msg] = PROCESSED
        return True


honest, broken = Replica("0x9a3f"), Replica(ZERO)
good = "pay bob 5"
for r, root in ((honest, "0x9a3f"), (broken, ZERO)):
    r.prove(good, root)
    assert r.process(good) and not r.process(good)
print("proven message honest True broken True")

forged = "pay mallory 100"
assert not honest.process(forged)
assert broken.process(forged)
print("never proven honest False broken True")

assert not broken.process(forged)                 # the very same message cannot be used twice
print("same message again broken False")
copies = [forged.replace("mallory", who) for who in ("dan", "eve", "frank")]
assert all(broken.process(c) for c in copies)     # a new recipient is a new message
assert not any(honest.process(c) for c in copies)
for c in copies:
    print("copy", c.split()[1], "honest False broken True")

# Both pieces are needed. With the old check (a message must be marked proven),
# the trusted zero root does no harm.
class OldReplica(Replica):
    def process(self, msg):
        if self.messages.get(msg) != "proven":
            return False
        self.messages[msg] = PROCESSED
        return True

    def prove(self, msg, root):
        assert root in self.confirm_at
        self.messages[msg] = "proven"


old = OldReplica(ZERO)
old.prove(good, ZERO)
assert old.process(good) and not old.process(forged)
print("old check with zero trusted, never proven False")
