"""The walk: N1 looks up balances in a B-tree inside a mapped file. Toy page numbers.

A page is in one of three places: in the process's table (plain read), only in the kernel's file
cache (minor fault: fill in the table, no disk), or only on disk (major fault).
"""
ROOT_PAGE, BRANCH_PAGE, LEAF_PAGE = 3, 70, 5120
ALICE = [ROOT_PAGE, BRANCH_PAGE, LEAF_PAGE]
BOB = [ROOT_PAGE, BRANCH_PAGE, LEAF_PAGE]   # Bob's balance shares Alice's leaf


def lookup(path, table, cache):
    events = []
    for page in path:
        if page in table:
            events.append("in memory")
            continue
        events.append("minor fault" if page in cache else "major fault")
        cache.add(page)
        table.add(page)
    return events


table, cache = {ROOT_PAGE, BRANCH_PAGE}, {ROOT_PAGE, BRANCH_PAGE}
first = lookup(ALICE, table, cache)
again = lookup(ALICE, table, cache)
bob = lookup(BOB, table, cache)
print("Alice first", first)
print("Alice again", again)
print("Bob        ", bob)
assert first == ["in memory", "in memory", "major fault"]
assert again == bob == ["in memory"] * 3

# A node restart empties its page table, not the kernel's file cache.
restart = lookup(ALICE, set(), cache)
print("after node restart", restart)
assert restart == ["minor fault"] * 3

# A reboot empties both.
reboot = lookup(ALICE, set(), set())
print("after reboot      ", reboot)
assert reboot == ["major fault"] * 3
