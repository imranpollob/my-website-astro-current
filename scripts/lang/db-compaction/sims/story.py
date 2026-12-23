"""The small picture on the cards: part six's four files of balances, merged into one."""
from _compact import TOMB, merge

# Oldest first, the same files part six ends with. File 4 holds only Bob's tombstone.
FILES = [
    {"Alice": 7, "Bob": 8, "Carol": 4},
    {"Alice": 6, "Dave": 9, "Erin": 2},
    {"Carol": 3, "Frank": 1, "Grace": 5},
    {"Bob": TOMB},
]


def newest(files, key):
    """(value or None, files checked), reading newest file first."""
    for n, f in enumerate(reversed(files), 1):
        if key in f:
            return (None if f[key] == TOMB else f[key]), n
    return None, len(files)


MERGED = merge(FILES, drop_tombstones=True)  # every file is in the merge, so the marker can go
ENTRIES_IN = sum(len(f) for f in FILES)
ENTRIES_OUT = len(MERGED)

if __name__ == "__main__":
    for name in ("Alice", "Bob", "Carol", "Grace"):
        value, _ = newest(FILES, name)
        after, one = newest([dict(MERGED)], name)
        assert value == after and one == 1, "the merge changed an answer"
        print("read", name, "value", value, "before and after the merge")
    assert dict(MERGED) == {"Alice": 6, "Carol": 3, "Dave": 9, "Erin": 2, "Frank": 1, "Grace": 5}
    assert (ENTRIES_IN, ENTRIES_OUT) == (10, 6)
    print("merged", " ".join(f"{k}={v}" for k, v in MERGED))
    print("entries", ENTRIES_IN, "to", ENTRIES_OUT)
