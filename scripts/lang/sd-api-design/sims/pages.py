"""Page numbers versus cursors over a toy payment list, newest first, three rows a page.

A row is (time, id). Page numbers count rows from the top every time. A cursor asks for the rows
that come after the last one seen. Sources for the behaviour: Use The Index, Luke ("Fetching the
next page"), Stripe's pagination docs and AIP-158.
"""
import random

SIZE = 3


def newest_first(rows):
    return sorted(rows, reverse=True)


def by_number(rows, page):
    return newest_first(rows)[(page - 1) * SIZE:page * SIZE]


def after(rows, cursor):
    return [r for r in newest_first(rows) if cursor is None or r < cursor][:SIZE]


def ids(rows):
    return " ".join(str(r[1]) for r in rows)


BASE = [(i, i) for i in range(101, 110)]  # payments 101..109

# A new payment lands between page one and page two.
rows = list(BASE)
one = by_number(rows, 1)
rows.append((110, 110))
two = by_number(rows, 2)
twice = [r for r in two if r in one]
assert ids(one) == "109 108 107" and ids(two) == "107 106 105"
assert ids(twice) == "107"
cur = after(rows, one[-1])
assert ids(cur) == "106 105 104" and not set(cur) & set(one)
assert (110, 110) not in cur  # the new row waits for the next visit
print("insert page1", ids(one))
print("insert list", ids(newest_first(rows)))
print("insert page2", ids(two))
print("insert repeated", ids(twice))
print("insert cursor", one[-1][1], "page2", ids(cur))

# A payment on page one is removed between page one and page two.
rows = list(BASE)
one = by_number(rows, 1)
rows.remove((108, 108))
two = by_number(rows, 2)
seen = set(one) | set(two)
missed = [r for r in newest_first(rows) if r > two[0] and r not in seen]
assert ids(two) == "105 104 103" and ids(missed) == "106"
cur = after(rows, one[-1])
assert ids(cur) == "106 105 104"
print("remove gone 108")
print("remove list", ids(newest_first(rows)))
print("remove page2", ids(two))
print("remove missed", ids(missed))
print("remove cursor page2", ids(cur))

# Removing the very row the cursor came from does not move the cursor: it holds that row's values.
rows = list(BASE)
one = by_number(rows, 1)
rows.remove(one[-1])
assert ids(after(rows, one[-1])) == "106 105 104"

# Two rows can share a time. A cursor on the time alone skips one; time plus id does not.
tied = [(5, 1), (4, 2), (3, 3), (3, 4), (2, 5), (1, 6)]
page = newest_first(tied)[:SIZE]
assert ids(page) == "1 2 4"
time_only = [r for r in newest_first(tied) if r[0] < page[-1][0]]
both = [r for r in newest_first(tied) if r < page[-1]]
assert (3, 3) not in time_only and (3, 3) in both
print("tie time-only misses", 3)


# Many random walks with inserts and removals: cursors never repeat a row, and never miss a row
# that was in the list from start to end. Page numbers do both.
def walk(seed, use_cursor):
    rng = random.Random(seed)
    rows = [(i, i) for i in range(1, 31)]
    start, clock, got, page, cursor = set(rows), 30, [], 1, None
    while True:
        part = after(rows, cursor) if use_cursor else by_number(rows, page)
        if not part:
            break
        got += part
        cursor, page = part[-1], page + 1
        if page <= 6:  # the list changes while Alice reads the first pages
            if rng.random() < 0.6:
                clock += 1
                rows.append((clock, clock))
            if rng.random() < 0.4:
                rows.remove(rng.choice(rows))
    stayed = start & set(rows)
    return len(got) - len(set(got)), len(stayed - set(got))


totals = {}
for name, use_cursor in (("numbers", False), ("cursor", True)):
    res = [walk(s, use_cursor) for s in range(1000)]
    totals[name] = (sum(r for r, _ in res), sum(m for _, m in res))
    print("random", name, "repeated", totals[name][0], "missed", totals[name][1])
assert totals["cursor"] == (0, 0)
assert totals["numbers"][0] > 0 and totals["numbers"][1] > 0
