"""A write lands in memory first. What survives a process crash, a power cut, and fsync."""

WRITEBACK_AFTER = 30     # toy seconds: the toy kernel writes a dirty page once it is this old


class Machine:
    def __init__(self):
        self.disk = {"balance": 10}
        self.cache = {}              # page -> (value, time it became dirty, or None if clean)
        self.now = 0

    def read(self, k):
        return self.cache[k][0] if k in self.cache else self.disk[k]

    def write(self, k, v):
        self.cache[k] = (v, self.now)        # returns at once; only memory has changed

    def fsync(self, k):
        v, _ = self.cache[k]
        self.disk[k] = v
        self.cache[k] = (v, None)

    def tick(self, seconds):
        self.now += seconds
        for k, (v, since) in list(self.cache.items()):
            if since is not None and self.now - since >= WRITEBACK_AFTER:
                self.fsync(k)

    def process_crash(self):
        pass                                  # the kernel and its cache carry on

    def power_cut(self):
        self.cache.clear()


def outcome(*steps):
    m = Machine()
    m.write("balance", 15)
    assert m.read("balance") == 15 and m.disk["balance"] == 10
    for name, *args in steps:
        getattr(m, name)(*args)
    return m.disk["balance"]


cut_early = outcome(("power_cut",))
crash_then_wait = outcome(("process_crash",), ("tick", 30))
waited = outcome(("tick", 30), ("power_cut",))
synced = outcome(("fsync", "balance"), ("power_cut",))
assert (cut_early, crash_then_wait, waited, synced) == (10, 15, 15, 15)
print("old 10 new 15")
print(f"power_cut_before_writeback disk {cut_early}")
print(f"program_crash_then_writeback disk {crash_then_wait}")
print(f"writeback_then_power_cut disk {waited}")
print(f"fsync_then_power_cut disk {synced}")
