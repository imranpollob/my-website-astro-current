"""The general idea: read all or jump, and three ways to join accounts to owners."""
import _toy as t

# ten pages of accounts: read them all, or jump to the pages you need
PAGES = 10
scan = PAGES * t.SEQ_PAGE
one, eight = 1 * t.JUMP_PAGE, 8 * t.JUMP_PAGE
assert (scan, one, eight) == (10, 4, 32) and one < scan < eight

ACCOUNTS = [(1, "Bob"), (2, "Alice"), (3, "Bob"), (4, "Alice")]
OWNERS = [("Bob", "Oslo"), ("Alice", "Rome")]


def nested_loop():
    out = []
    for i, owner in ACCOUNTS:
        for name, city in OWNERS:
            if name == owner:
                out.append((i, owner, city))
    return out


def hash_join():
    table = dict(OWNERS)
    return [(i, owner, table[owner]) for i, owner in ACCOUNTS]


def merge_join():
    left = sorted(ACCOUNTS, key=lambda a: a[1])
    right = sorted(OWNERS)
    out, j = [], 0
    for i, owner in left:
        while right[j][0] < owner:
            j += 1
        out.append((i, owner, right[j][1]))
    return out


assert sorted(nested_loop()) == sorted(hash_join()) == sorted(merge_join())
print("pages:", PAGES, "scan", scan, "one jump", one, "eight jumps", eight)
for row in merge_join():
    print(*row)
