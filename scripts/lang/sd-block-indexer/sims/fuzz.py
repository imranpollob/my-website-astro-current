"""Random toy chain with reorgs up to 3 blocks deep. Checks the indexer at every step."""
import random

from _chain import Crash, Indexer, Naive, Node, block, rebuild, rows_of, wrong_rows

PEOPLE = ["Alice", "Bob", "Mallory"]
TOY_FINAL_DEPTH = 4       # toy watermark: head minus 4, never reached by a 3-block reorg
SEED, STEPS = 7, 2000


def txs(r):
    return [(*r.sample(PEOPLE, 2), r.randint(1, 9)) for _ in range(r.randint(0, 3))]


def step(r, node, i):
    """Extend the chain, or replace its last 1 to 3 blocks. Returns the reorg depth."""
    if r.random() < 0.75 or len(node.chain) <= TOY_FINAL_DEPTH:
        node.add(txs(r), f"s{i}")
        return 0
    depth = r.choice([1, 1, 2, 3])
    gone = node.drop(depth)
    carried = [t for b in gone for t in b.txs if r.random() < 0.6]   # some payments return
    for j in range(depth + r.choice([0, 1])):
        mine, carried = carried[:2], carried[2:]
        node.add(mine + txs(r)[:1], f"s{i}-{j}")
    return depth


def follow():
    r = random.Random(SEED)
    genesis = block(0, "0" * 64, [])
    node = Node(genesis)
    good, naive = Indexer(genesis), Naive(genesis)
    depths, frozen, mark, checks = {}, {}, 0, 0
    for i in range(STEPS):
        d = step(r, node, i)
        if d:
            depths[d] = depths.get(d, 0) + 1
        naive.on_head(node.head, node)
        if r.random() < 0.2:                # a header is missed: the parent walk fills the gap
            continue
        if r.random() < 0.05:               # a crash before commit, then a retry
            before = good.rows()
            if not (good.has(node.head.hash) and good.head()[1] == node.head.hash):
                try:
                    good.on_head(node.head, node, crash=True)
                except Crash:
                    assert good.rows() == before
        good.on_head(node.head, node)
        good.on_head(node.head, node)       # the same header twice changes nothing
        assert good.rows() == rebuild(node.chain), f"step {i}"
        checks += 1
        mark = max(mark, node.head.number - TOY_FINAL_DEPTH)
        for b in node.chain[: mark + 1]:    # nothing at or below the watermark ever changes
            assert frozen.setdefault(b.number, b.hash) == b.hash
    assert good.rows() == rebuild(node.chain)

    # A second service rebuilds the same table from the change log alone, stopping and resuming.
    log = good.changes()
    view, offset = set(), 0
    for stop in (len(log) // 3, len(log) // 2, len(log)):
        for pos, kind, _, rows in good.changes(offset):
            if pos > stop:
                break
            view = view | {tuple(x) for x in rows} if kind == "add" else view - {tuple(x) for x in rows}
            offset = pos
    assert sorted(view) == good.rows()
    ignores_undo = {tuple(x) for _, k, _, rows in log if k == "add" for x in rows}
    assert len(ignores_undo) > len(view)

    ghost, missing = wrong_rows(naive.table, node.chain)
    print("steps", STEPS, "reorgs by depth", dict(sorted(depths.items())))
    print("table checked against a fresh rebuild", checks, "times")
    print("head", node.head.number, "rows", len(good.rows()), "change log entries", len(log))
    print("naive indexer: ghost rows", len(ghost), "missing rows", len(missing))
    print("a reader that ignores undo entries keeps", len(ignores_undo) - len(view), "extra rows")
    assert set(depths) == {1, 2, 3} and ghost and missing


def backfill():
    """Workers load finalized history out of order while the follower tracks the head."""
    r = random.Random(SEED + 1)
    node = Node(block(0, "0" * 64, []))
    for i in range(1000):
        node.add(txs(r), f"h{i}")
    final = node.head.number - TOY_FINAL_DEPTH
    follower = Indexer(node.at(final))          # starts at the watermark and walks forward
    jobs = [list(range(a, min(a + 249, final) + 1)) for a in range(1, final + 1, 250)]
    order = []
    while any(jobs):                            # the workers take turns in a random order
        job = r.choice([j for j in jobs if j])
        order.append(job.pop(0))
    assert order != sorted(order) and sorted(order) == list(range(1, final + 1))
    for i, n in enumerate(order):
        with follower.db:
            follower.insert_rows(rows_of(node.at(n)))
        if i % 25 == 0:                         # new blocks and reorgs keep arriving meanwhile
            step(r, node, 5000 + i)
            follower.on_head(node.head, node)
    follower.on_head(node.head, node)
    assert follower.rows() == rebuild(node.chain)
    print("backfill: ranges", len(jobs), "out of order, plus the head follower: equals a full rebuild")


follow()
backfill()
