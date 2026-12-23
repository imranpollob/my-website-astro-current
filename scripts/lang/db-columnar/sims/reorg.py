"""Removing a dropped block from append-only columns with cancelling rows.

Toy model of the idea in ClickHouse's CollapsingMergeTree: a row with sign -1
cancels the matching row with sign 1, and a later merge removes the pair.
"""
rows = [  # block, who, amount, sign
    (101, "Alice", 5, 1),
    (101, "Bob", 2, 1),
    (102, "Alice", 7, 1),
]
before = sum(a * s for _, _, a, s in rows)
assert before == 14
dropped = [r for r in rows if r[0] == 102]                   # block 102 is replaced
rows += [(b, w, a, -1) for b, w, a, _ in dropped]            # only appends
after = sum(a * s for _, _, a, s in rows)
assert after == sum(a for b, _, a, s in rows if b != 102 and s == 1) == 7
merged = [r for r in rows if r[0] != 102]                    # the merge drops the pair
assert sum(a * s for _, _, a, s in merged) == after and len(merged) == 2
for i, row in enumerate(rows):                               # the last one is the cancel row
    print(f"row{i}", *row)
print("dropped_block", dropped[0][0])
print("before", before)
print("after_cancel", after)
print("rows_before_merge", len(rows), "rows_after_merge", len(merged))
