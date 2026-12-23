"""Alice's balance on a toy cache: how it goes stale, and three ways to keep it honest."""


class Db:
    def __init__(self, v):
        self.v = v
        self.reads = 0

    def read(self):
        self.reads += 1
        return self.v


class Cache:
    def __init__(self, db, ttl=None):
        self.db, self.ttl, self.val, self.exp = db, ttl, None, None

    def get(self, now):
        if self.val is not None and (self.exp is None or now < self.exp):
            return self.val, "hit"
        v = self.db.read()                      # miss: read through and keep a copy
        self.val, self.exp = v, (None if self.ttl is None else now + self.ttl)
        return v, "miss"

    def delete(self):
        self.val = None

    def put(self, v, now):
        self.val, self.exp = v, (None if self.ttl is None else now + self.ttl)


# A. no invalidation, no expiry: the cache keeps the old balance
db = Db(10); c = Cache(db)
assert c.get(0) == (10, "miss") and c.get(1) == (10, "hit")
db.v = 5                                        # Alice sends five coins
print("A cache says", c.get(2)[0], "database says", db.v)
assert c.get(2) == (10, "hit") and db.v == 5    # stale read
# B. write to the database, then delete the key (the Memcache paper's way)
db = Db(10); c = Cache(db)
assert c.get(0) == (10, "miss") and c.get(1) == (10, "hit")
db.v = 5; c.delete()
r1, r2 = c.get(2), c.get(3)
print("B after delete", r1, r2)
assert r1 == (5, "miss") and r2 == (5, "hit") and db.reads == 2
# deleting twice changes nothing (deletes are idempotent), but setting an old value twice could undo a newer one
c.delete(); c.delete()
assert c.get(4) == (5, "miss")
# C. write-through: update the database and the cache together
db = Db(10); c = Cache(db)
c.get(0)
db.v = 5; c.put(5, 2)
print("C write-through read", c.get(3))
assert c.get(3) == (5, "hit")
# D. expiry bounds the lie: with ttl 30, a stale read lasts less than 30 seconds, whenever the write comes
TTL = 30
worst = 0
for write_at in range(0, 31):
    db = Db(10); c = Cache(db, ttl=TTL)
    c.get(0)
    stale_for = 0
    for now in range(1, 100):
        if now == write_at:
            db.v = 5
        v, _ = c.get(now)
        if now >= write_at and v != db.v:
            stale_for += 1
    worst = max(worst, stale_for)
    assert stale_for < TTL
print(f"ttl {TTL} worst stale seconds {worst}")
assert worst == TTL - 1
# a shorter ttl means fewer stale seconds but more database reads
def reads_for(ttl):
    db = Db(10); c = Cache(db, ttl=ttl)
    for now in range(0, 120):
        c.get(now)
    return db.reads
print(f"database reads in 120 s: ttl 10 {reads_for(10)} ttl 30 {reads_for(30)} ttl 60 {reads_for(60)}")
assert reads_for(10) > reads_for(30) > reads_for(60)
