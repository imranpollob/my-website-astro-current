"""A failed fsync, as some kernels handle it: the data that could not be written is marked clean.
Calling fsync again then succeeds, although the disk still has the old value. Replaying the log
writes it again. A toy model of the behaviour the Postgres wiki and release notes describe."""


class Kernel:
    def __init__(self):
        self.cache, self.dirty, self.disk = {}, set(), {"alice": 100}
        self.fail_next = False

    def write(self, key, value):
        self.cache[key] = value
        self.dirty.add(key)

    def fsync(self):
        if self.fail_next:
            self.fail_next = False
            self.dirty.clear()                 # marked clean although nothing was written
            return "error"
        for key in sorted(self.dirty):
            self.disk[key] = self.cache[key]
        self.dirty.clear()
        return "ok"


log = [("alice", 70)]                          # already safe on disk
k = Kernel()
k.write("alice", 70)
k.fail_next = True
first = k.fsync()
second = k.fsync()
print(f"first fsync {first}, second fsync {second}, disk has {k.disk['alice']}, expected 70")
assert (first, second, k.disk["alice"]) == ("error", "ok", 100)

for key, value in log:                         # stop, restart, replay the log
    k.write(key, value)
assert k.fsync() == "ok" and k.disk["alice"] == 70
print(f"after replaying the log: disk has {k.disk['alice']}")
