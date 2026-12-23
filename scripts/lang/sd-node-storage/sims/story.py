"""The deck's story: Alice has 10, two blocks build on slot 100, one branch wins."""
from _store import Store

START = {"Alice": 10, "Bob": 0, "Shop": 0}
BLOCKS = [  # slot, parent, payments (from, to, amount)
    (101, 100, [("Alice", "Bob", 3)]),
    (102, 100, [("Alice", "Shop", 5)]),
    (103, 101, [("Alice", "Bob", 1)]),
]

for slot, parent, pays in BLOCKS:
    for a, b, n in pays:
        print("pay", slot, a, b, n)

store = Store()
copies = {100: dict(START)}  # the correct but huge way: a whole copy of the state per block
store.add_block(100, None, START)
for slot, parent, pays in BLOCKS:
    state = dict(copies[parent])
    writes = {}
    for a, b, n in pays:
        assert state[a] >= n
        state[a] -= n
        state[b] += n
        writes[a], writes[b] = state[a], state[b]
    copies[slot] = state
    store.add_block(slot, parent, writes)

for slot, state in copies.items():
    for acct in START:
        assert store.read(acct, slot) == state[acct], (acct, slot)
    print("slot", slot, "reads", " ".join(f"{a}={store.read(a, slot)}" for a in START))

# one table, overwritten in place: block 101 runs, then block 102 runs on the changed table
table = dict(START)
for slot in (101, 102):
    for a, b, n in BLOCKS[slot - 101][2]:
        table[a] -= n
        table[b] += n
    if slot == 101:
        assert table["Alice"] == 7
assert table["Alice"] == 2 and copies[102]["Alice"] == 5
print("inplace after101 alice 7 after102", table["Alice"], "right", copies[102]["Alice"])


# the trap: taking the highest slot instead of following your own parents
def highest(acct, upto):
    return store.versions[acct][max(s for s in store.versions[acct] if s <= upto)]


assert highest("Shop", 102) == 5 and store.read("Shop", 101) == 0
assert highest("Alice", 102) == 5 and store.read("Alice", 101) == 7
print("highest-slot shop", highest("Shop", 102), "right", store.read("Shop", 101))
print("highest-slot alice", highest("Alice", 102), "right", store.read("Alice", 101))

for acct in START:
    print("versions", acct, " ".join(f"{s}:{v}" for s, v in sorted(store.versions[acct].items())))
before = store.rows()
store.root(103)
after = store.rows()
assert (before, after) == (9, 3)
assert all(len(v) == 1 for v in store.versions.values())
assert store.versions == {"Alice": {103: 6}, "Bob": {103: 4}, "Shop": {100: 0}}
for acct in START:
    assert store.read(acct, 103) == copies[103][acct]
    ((s, v),) = store.versions[acct].items()
    print("kept", acct, f"{s}:{v}")
print("rows", before, "->", after)
