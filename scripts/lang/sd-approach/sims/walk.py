"""Toy model of the walk: one database machine versus a second copy, when the first machine dies."""


class Store:
    def __init__(self, copies):
        self.copies = [dict() for _ in range(copies)]
        self.alive = [True] * copies

    def write(self, key, val):
        n = 0
        for i, c in enumerate(self.copies):
            if self.alive[i]:
                c[key] = val
                n += 1
        return n

    def read(self, key):
        for i, c in enumerate(self.copies):
            if self.alive[i] and key in c:
                return c[key]
        return None

    def kill(self, i):
        self.alive[i] = False
        self.copies[i].clear()          # the machine and its disk are gone


for copies, want in ((1, None), (2, "paid")):
    s = Store(copies)
    assert s.write("p17", "paid") == copies         # written to every live copy
    s.kill(0)                                       # the first machine dies
    got = s.read("p17")
    assert got == want, (copies, got)
    print("copies %d after first machine dies: check returns %s" % (copies, got))
