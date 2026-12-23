"""The names on the cards: three flushes, a walk, a delete, and the two ways to get a delete wrong."""
from _lsm import LSM, TOMB, merge


def show(f):
    return " ".join(f"{k}={v}" for k, v in f)


db = LSM(capacity=3)

# Bob, then Alice, then Carol arrive. The memtable keeps them sorted, the log keeps arrival order.
db.put("Bob", 8)
db.put("Alice", 7)
assert sorted(db.mem) == ["Alice", "Bob"] and [k for k, _ in db.log] == ["Bob", "Alice"]
print("log order", " ".join(k for k, _ in db.log), "memtable order", " ".join(sorted(db.mem)))
before = dict(db.mem)
db.power_cut()
assert db.mem == before
print("after a power cut the log rebuilds", show(sorted(db.mem.items())))
db.put("Carol", 4)
assert db.files == [(("Alice", 7), ("Bob", 8), ("Carol", 4))] and not db.mem and not db.log
print("file 1", show(db.files[0]))

# A new value for Alice leaves file 1 as it was.
db.put("Dave", 9)
db.put("Alice", 6)
assert db.files[0] == (("Alice", 7), ("Bob", 8), ("Carol", 4))
assert db.get("Alice") == (6, 0, "memtable")
db.put("Erin", 2)
print("file 2", show(db.files[1]))
db.put("Grace", 5)
db.put("Carol", 3)
db.put("Frank", 1)
print("file 3", show(db.files[2]))

for name in ("Alice", "Bob", "Zed"):
    value, checked, where = db.get(name)
    print("read", name, "value", value, "files checked", checked, "in", where)
assert db.get("Alice") == (6, 2, "file 2")
assert db.get("Bob") == (8, 3, "file 1")
assert db.get("Zed") == (None, 3, "nowhere")

# Delete Bob while the only copy sits in file 1: the marker in memory hides it.
closed = LSM(capacity=3)
closed.files = list(db.files)
closed.delete("Bob")
assert closed.get("Bob") == (None, 0, "memtable") and dict(closed.files[0])["Bob"] == 8
print("delete with the only copy on disk: Bob reads", closed.get("Bob")[0])

# Bob changes again, still in memory, and then closes the account.
db.put("Bob", 3)
assert db.get("Bob") == (3, 0, "memtable")

wrong = LSM(capacity=3)
wrong.files, wrong.mem = list(db.files), dict(db.mem)
del wrong.mem["Bob"]  # the shortcut: just erase it from memory
value, _, where = wrong.get("Bob")
assert (value, where) == (8, "file 1")
print("erase from memory only: Bob reads", value, "from", where)

db.delete("Bob")
assert db.get("Bob") == (None, 0, "memtable")
assert dict(db.files[0])["Bob"] == 8
print("tombstone: Bob reads", db.get("Bob")[0], "while file 1 still holds", dict(db.files[0])["Bob"])

# Flush it, so the tombstone sits in file 4 above Bob's 8 in file 1.
db.flush()
assert dict(db.files[3]) == {"Bob": TOMB} and db.get("Bob") == (None, 1, "file 4")

# A merge that skips file 1 must keep the tombstone.
partial = merge(db.files[1:], drop_tombstones=True)
back = dict(merge([db.files[0], partial], drop_tombstones=False))
assert back["Bob"] == 8
print("merge files 2 to 4 and drop the marker: Bob reads", back["Bob"])
kept = dict(merge(db.files[1:], drop_tombstones=False))
assert kept["Bob"] == TOMB
full = dict(merge(db.files, drop_tombstones=True))
assert "Bob" not in full and full["Alice"] == 6 and full["Carol"] == 3
print("merge all four: Bob", "Bob" in full, "Alice", full["Alice"], "entries", len(full), "of", sum(len(f) for f in db.files))

# The cover: new values waiting in memory above the same three files.
cover = LSM(capacity=10)
cover.files = list(db.files[:3])
for name, value in (("Alice", 2), ("Dave", 4), ("Erin", 9)):
    cover.put(name, value)
assert len(cover.files) == 3 and cover.get("Alice") == (2, 0, "memtable")
print("cover memtable", show(sorted(cover.mem.items())))
