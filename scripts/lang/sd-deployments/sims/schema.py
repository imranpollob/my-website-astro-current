"""Toy schema change from column `name` to `full_name`, one deploy at a time.

While a deploy rolls out, the old and the new code run side by side on the same table.
"""


class Missing(Exception):
    pass


# version: (columns written, column read)
CODE = {"v1": (("name",), "name"),
        "v2": (("name", "full_name"), "name"),
        "v3": (("name", "full_name"), "full_name"),
        "v4": (("full_name",), "full_name")}


def write(cols, rows, who, key, value):
    for c in CODE[who][0]:
        if c not in cols:
            raise Missing(c)
    for c in CODE[who][0]:
        rows.setdefault(key, {})[c] = value


def read(cols, rows, who, key):
    col = CODE[who][1]
    if col not in cols:
        raise Missing(col)
    return rows[key].get(col)


def mixed_ok(cols, rows, a, b):
    """Every write by either version must be read back right by both."""
    for w in (a, b):
        for r in (a, b):
            write(cols, rows, w, "alice", "new-" + w)
            if read(cols, rows, r, "alice") != "new-" + w:
                return False
    return True


# One step: rename the column while v1 copies still run.
try:
    read({"full_name"}, {"alice": {"full_name": "Alice"}}, "v1", "alice")
    raise AssertionError("old code should fail")
except Missing as e:
    print(f"rename in one step: old code cannot find {e}")

cols = {"name"}
rows = {"alice": {"name": "Alice"}, "bob": {"name": "Bob"}, "carol": {"name": "Carol"}}
cols.add("full_name")                                             # expand
assert read(cols, rows, "v1", "bob") == "Bob"
print("expand: old code still works")
assert mixed_ok(cols, rows, "v1", "v2")
print("write both: old and new code agree")
for r in rows.values():                                           # backfill, after v1 is gone
    r["full_name"] = r["name"]
assert all(r["full_name"] == r["name"] for r in rows.values())
print(f"backfill: {len(rows)} rows match")
assert mixed_ok(cols, rows, "v2", "v3")
print("switch reads: old and new code agree")
assert mixed_ok(cols, rows, "v3", "v4")
print("stop writing the old column: old and new code agree")
cols.discard("name")                                              # contract
write(cols, rows, "v4", "bob", "Robert")
assert read(cols, rows, "v4", "bob") == "Robert"
print("contract: old column dropped")

# Trap: backfill while a v1 copy still writes only `name`.
rows = {"bob": {"name": "Bob"}}
both = {"name", "full_name"}
rows["bob"]["full_name"] = rows["bob"]["name"]                    # copied too early
write(both, rows, "v1", "bob", "Robert")                          # v1 changes it afterwards
assert read(both, rows, "v3", "bob") == "Bob"
print(f"backfill too early: new code reads {read(both, rows, 'v3', 'bob')} instead of {rows['bob']['name']}")

# Trap: going back two steps after the old column stopped being written.
rows = {"bob": {"name": "Bob", "full_name": "Bob"}}
write(both, rows, "v4", "bob", "Robert")
assert read(both, rows, "v3", "bob") == "Robert" and read(both, rows, "v2", "bob") == "Bob"
print("after old writes stop: one step back is safe, two steps back reads stale data")
