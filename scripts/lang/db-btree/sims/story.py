"""The small trees the figures draw: accounts by number, then shortened transaction hashes.

Toy pages hold at most four keys. Hashes are cut to four hex characters.
"""
from copy import deepcopy

from _btree import Page, Tree

CAP = 4
ALICE, TARGET = 57, "7f3a"


def accounts():
    """Two levels: one page of signposts over four leaves of account numbers."""
    leaves = [Page([7, 12, 19]), Page([25, 31, 44]), Page([50, 57, 68]), Page([75, 81, 93])]
    t = Tree(CAP, Page([25, 50, 75], leaves))
    t.check()
    return t


def hashes():
    """Three levels. The root and the leaf that holds 7f3a are full."""
    def inner(seps, leaves):
        return Page(seps, [Page(k) for k in leaves])

    i0 = inner(["1000", "2000"], [["04c1", "0b9e"], ["13aa", "1d07"], ["24f0", "2c6b"]])
    i1 = inner(["3800", "4400"], [["3112", "35d9"], ["3b40", "41e7"], ["4790", "4c2a"]])
    i2 = inner(["6400", "7c00", "8800"],
               [["52b3", "5e18"], ["6a2f", "71c8"], ["7c00", "7d91", TARGET, "8421"], ["8c55", "9b02"]])
    i3 = inner(["a800", "b800"], [["a13f", "a56c"], ["a9e4", "b30d"], ["ba71", "c4f8"]])
    i4 = inner(["d800", "e800"], [["cb26", "d19a"], ["dc83", "e35f"], ["ea0b", "f7d2"]])
    t = Tree(CAP, Page(["3000", "5000", "a000", "c800"], [i0, i1, i2, i3, i4]))
    t.check()
    return t


# Where the four rows of Alice's leaf live: key -> (table page, slot). Toy places.
WHERE = dict(zip(["7c00", "7d91", TARGET, "8421"], [(12, 1), (3, 2), (7, 3), (9, 1)]))
# A few table pages as the card draws them: rows sit in no order.
TABLE = [(3, ["b30d", "7d91", "04c1"]), (7, ["f7d2", "13aa", TARGET]), (12, ["7c00", "cb26", "41e7"])]

ROOM_KEY = "6f05"          # goes into a leaf with room
SPLIT_KEY = "80b6"         # lands in the full leaf
LATER = ["7700", "7a13"]   # later inserts that split all the way to the root


def states():
    """The hash tree before and after each insert the cards show."""
    t = hashes()
    out = {"start": deepcopy(t)}
    keys = t.check()

    # A leaf with room: one page changes.
    before = [list(l.keys) for l in t.leaves()]
    assert t.insert(ROOM_KEY) == []
    after = [list(l.keys) for l in t.leaves()]
    assert sum(a != b for a, b in zip(before, after)) == 1
    out["room"] = deepcopy(t)

    # A full leaf splits; a COPY of one key goes up and the key stays in a leaf.
    ev = t.insert(SPLIT_KEY)
    assert [e[0] for e in ev] == ["leaf"]
    kind, up, left, right = ev[0]
    assert up == right[0] == TARGET and t.find(up)
    out["split"], out["split_ev"] = deepcopy(t), ev

    # Splits climb: leaf, then its parent, then the root, and a new root appears.
    assert t.insert(LATER[0]) == []
    out["full"] = deepcopy(t)
    ev = t.insert(LATER[1])
    assert [e[0] for e in ev] == ["leaf", "inner", "inner", "new-root"], ev
    moved = ev[1][1]
    assert moved not in ev[1][2] + ev[1][3]          # an inner split moves the key up
    assert out["full"].height() == 3 and t.height() == 4
    out["root"], out["root_ev"] = deepcopy(t), ev

    got = t.check()
    assert got == sorted(keys + [ROOM_KEY, SPLIT_KEY] + LATER)
    assert all(t.find(k) and len(t.path(k)) == 4 for k in got)
    return out


if __name__ == "__main__":
    a = accounts()
    path = a.path(ALICE)
    assert a.find(ALICE) and len(path) == 2
    keys, read = a.scan(30, 80)
    assert keys == [31, 44, 50, 57, 68, 75] and read == 3, (keys, read)
    print("accounts: path to", ALICE, "->", [p.keys for p in path])
    print("accounts 30 to 80:", keys, "from", read, "linked leaves")
    s = states()
    t = s["start"]
    root, mid, leaf = t.path(TARGET)
    assert root.kids.index(mid) == 2 and len(root.kids) == 5          # "take the middle branch"
    assert list(WHERE) == leaf.keys
    rows = dict(TABLE)
    assert WHERE[TARGET] == (7, 3) and rows[7][3 - 1] == TARGET        # "table page seven, slot three"
    assert all(rows[p][s_ - 1] == k for k, (p, s_) in WHERE.items() if p in rows)
    assert [r for _, rs in TABLE for r in rs] != sorted(r for _, rs in TABLE for r in rs)
    print("table place of", TARGET, "->", WHERE[TARGET])
    print("walk to", TARGET, "->", [p.keys for p in t.path(TARGET)])
    for name in ("split_ev", "root_ev"):
        for e in s[name]:
            print(name, *e)
    print("height before", s["full"].height(), "after", s["root"].height())
