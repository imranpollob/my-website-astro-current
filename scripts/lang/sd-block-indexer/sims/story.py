"""The scripted reorgs the cards show. Every table on a card comes from here."""
from _chain import Crash, Indexer, Naive, Node, block, rebuild, wrong_rows

B99 = block(99, "0" * 64, [("Bob", "Alice", 1)])
T100 = [("Alice", "Bob", 3)]
OLD101 = [("Bob", "Alice", 2), ("Mallory", "Alice", 9)]
NEW101 = [("Bob", "Alice", 2), ("Bob", "Mallory", 4)]
NEW102 = [("Alice", "Bob", 1)]


def one_deep():
    """Block 101 is replaced, then 102 arrives on top of the new 101."""
    node = Node(B99)
    good, naive = Indexer(B99), Naive(B99)
    b100 = node.add(T100)
    old101 = node.add(OLD101, "old")
    for x in (good, naive):
        x.on_head(b100, node)
        x.on_head(old101, node)
    before = good.rows()
    node.drop(1)
    new101 = node.add(NEW101, "new")
    new102 = node.add(NEW102, "new")
    return dict(node=node, good=good, naive=naive, b100=b100, old101=old101,
                new101=new101, new102=new102, before=before)


def two_deep():
    """Blocks 101 and 102 are replaced by a longer branch 101, 102, 103."""
    node = Node(B99)
    good = Indexer(B99)
    b100 = node.add(T100)
    old101 = node.add(OLD101, "old")
    old102 = node.add([("Mallory", "Bob", 5)], "old")
    for b in (b100, old101, old102):
        good.on_head(b, node)
    mark = good.changes()[-1][0]
    node.drop(2)
    new = [node.add(NEW101, "new2"), node.add(NEW102, "new2"), node.add([("Bob", "Alice", 6)], "new2")]
    undone, added = good.on_head(new[-1], node)
    log = [(k, n) for _, k, n, _ in good.changes(mark)]
    return dict(b100=b100, old=[old101, old102], new=new, undone=undone, added=added, log=log,
                rows=good.rows(), node=node)


def show(rows):
    return ["  %d %s -> %s %d" % (r[2], r[3], r[4], r[5]) for r in sorted(rows, key=lambda r: (r[2], r[1]))]


if __name__ == "__main__":
    s = one_deep()
    node, good, naive = s["node"], s["good"], s["naive"]
    for k in ("b100", "old101", "new101", "new102"):
        b = s[k]
        print(k, b.number, b.hash[:4], "parent", b.parent[:4])

    # A number looks the same before and after; a hash does not.
    assert s["old101"].number == s["new101"].number and s["old101"].hash != s["new101"].hash
    assert s["new102"].parent == s["new101"].hash != s["old101"].hash
    assert s["new101"].parent == s["b100"].hash          # block 100 is the common ancestor

    # The naive indexer: 101 rows from a block that is gone, and a missing payment.
    naive.on_head(s["new102"], node)
    ghost, missing = wrong_rows(naive.table, node.chain)
    print("naive ghost", ghost)
    print("naive missing", missing)
    assert ghost == [(101, "Mallory", "Alice", 9)] and missing == [(101, "Bob", "Mallory", 4)]

    # A crash before commit changes nothing at all.
    before = good.rows()
    try:
        good.on_head(s["new102"], node, crash=True)
    except Crash:
        pass
    assert good.rows() == before == s["before"] and good.head() == (101, s["old101"].hash)
    print("crash mid-swap: tables unchanged")

    undone, added = good.on_head(s["new102"], node)
    assert (undone, added) == (1, [101, 102]) and good.rows() == rebuild(node.chain)
    print("swap: undone", undone, "added", added)
    print("\n".join(show(good.rows())))

    # The same block again (a restart, a repeated message): the key is already there.
    n = len(good.rows())
    with good.db:
        good.insert_rows([(s["new101"].hash, i, 101, *t) for i, t in enumerate(s["new101"].txs)])
    assert len(good.rows()) == n and good.on_head(s["new102"], node) == (0, [])
    print("replay: rows before", n, "after", len(good.rows()))
    # Without a key the same replay doubles the rows.
    plain = [r for r in good.rows() if r[2] == 101]
    assert len(plain + plain) == 4
    # Bob's payment sits in both versions of 101 under two different keys.
    both = [(b.hash, i) for b in (s["old101"], s["new101"]) for i, t in enumerate(b.txs) if t == ("Bob", "Alice", 2)]
    assert len(set(both)) == 2
    print("keys for Bob's 2:", ["%s/%d" % (h[:4], i) for h, i in both])

    # Asking by number can answer about another block. Asking by hash cannot.
    by_number = node.logs_by_number(101)
    by_hash = node.logs_by_hash(s["old101"].hash)
    assert by_number == list(s["new101"].txs) and by_number != list(s["old101"].txs)
    assert by_hash == list(s["old101"].txs)
    print("by number 101 gives", by_number)
    print("by hash", s["old101"].hash[:4], "gives", by_hash)

    d = two_deep()
    print("two deep: undone", d["undone"], "added", d["added"])
    print("log", d["log"])
    assert d["undone"] == 2 and d["added"] == [101, 102, 103]
    assert d["log"] == [("undo", 102), ("undo", 101), ("add", 101), ("add", 102), ("add", 103)]
    assert d["rows"] == rebuild(d["node"].chain)
    print("\n".join(show(d["rows"])))
